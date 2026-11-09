#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
QC 独立复算 · MUL-196 / 第2.1批 零售ISP S5
裁定对象：commit 20ef21c（logic-modeler 交付）
只读盘上产物 + 字段源（S1 blob / 业务目录.xlsx / 业务对象20261105.xlsx），
不复用 S5_执行脚本.py / S5_断言校验.py 的任何中间量。
输出：03_审计/抽检记录_MUL-196.csv
纪律：每个数字由本脚本现算，禁手填（MUL-104 手写快照禁令）。

jac 双口径并列（判定交付声明能否被任一正本口径复现）：
  raw  = 原始 Jaccard（S3_执行脚本.py docstring 的 S_attr 正本口径）
  skel = 剔除公共骨架后的 Jaccard（S4_执行脚本.py 实际口径，同 qc_复算_MUL-188.py 的 SKEL 常量）
"""
import csv, io, os, re, subprocess, hashlib, collections
import openpyxl

BASE = "/home/knodo/catalog-workspace"
TASK = "20261109_第2.1批_零售ISP挂载"
REV = "20ef21c"
BL_S1 = "1b205f1"
CAT = f"{BASE}/04_知识/平台四目录/业务目录.xlsx"
OBJ = f"{BASE}/04_知识/平台四目录/业务对象20261105.xlsx"
OUT = f"{BASE}/03_审计"
os.chdir(BASE)

R = []


def ck(bucket, item, expect, actual, ok, note=""):
    R.append({"抽检桶": bucket, "对象/检查项": item, "交付声明(期望)": str(expect),
              "QC实测": str(actual), "判定": "PASS" if ok else "FAIL", "备注": note})


def blob(rev, p):
    r = subprocess.run(["git", "show", f"{rev}:{p}"], capture_output=True)
    if r.returncode:
        raise SystemExit(f"blob 缺失 {rev}:{p}")
    return r.stdout


def rd(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


# ================================================================ A0 开检
ok_commit = subprocess.run(["git", "cat-file", "-e", f"{REV}^{{commit}}"]).returncode == 0
ck("A0 开检", "交付 commit 在本容器可独立取证（git cat-file -e）", True, ok_commit, ok_commit, REV)

FILES = ["产物/S5_SP3终裁结果.csv", "产物/S5_副本对照_零售ISP.csv", "产物/S5_审校意见单.md",
         "产物/S5_属性级归属明细.csv", "产物/S5_概念模型_零售ISP.md", "产物/S5_逻辑模型_L4归并.csv",
         "审计/S5_可失败性实证_快速版.csv", "审计/S5_执行脚本.py", "审计/S5_断言校验.py",
         "审计/S5_自证件_快速版.csv"]
same = sum(1 for f in FILES
           if hashlib.md5(blob(REV, f"{TASK}/{f}")).hexdigest()
           == hashlib.md5(open(f"{TASK}/{f}", "rb").read()).hexdigest())
ck("A0 开检", "10 件产物 md5 与交付 commit blob 一致（可开检，非 BLOCKED）", 10, same, same == 10,
   "工作区与 commit 零漂移")

names = [n for n in subprocess.run(["git", "-c", "core.quotepath=false", "show", "--name-only",
                                    "--format=", REV], capture_output=True, text=True).stdout.split("\n") if n.strip()]
ck("A0 开检", "交付 commit 文件清单 ⊆ 本任务夹（白名单点名，禁 add -A）",
   f"{len(names)} 件全在夹内", f"{sum(1 for n in names if TASK in n)}/{len(names)}",
   all(TASK in n for n in names), "；".join(os.path.basename(n) for n in names))

# ================================================================ 输入装载
S1 = list(csv.DictReader(io.StringIO(blob(BL_S1, f"{TASK}/产物/S1_注释补全.csv").decode("utf-8-sig"))))
S4 = rd(f"{TASK}/产物/S4_L3判定.csv")
S4_OLD = list(csv.DictReader(io.StringIO(blob("1b205f1", f"{TASK}/产物/S4_L3判定.csv").decode("utf-8-sig"))))
SP3_IN = rd(f"{TASK}/产物/S4_转S5终裁清单.csv")
SP3 = rd(f"{TASK}/产物/S5_SP3终裁结果.csv")
L4 = rd(f"{TASK}/产物/S5_逻辑模型_L4归并.csv")
ATTR = rd(f"{TASK}/产物/S5_属性级归属明细.csv")
COPY = rd(f"{TASK}/产物/S5_副本对照_零售ISP.csv")
SELF = rd(f"{TASK}/审计/S5_自证件_快速版.csv")
CONCEPT = open(f"{TASK}/产物/S5_概念模型_零售ISP.md", encoding="utf-8").read()
REVIEW = open(f"{TASK}/产物/S5_审校意见单.md", encoding="utf-8").read()
TXT = {x["表英文名称"]: x["终裁依据"] for x in SP3}

wb = openpyxl.load_workbook(CAT, read_only=True)
rows = wb.worksheets[0].iter_rows(values_only=True)
hdr = next(rows)
ix = {h: i for i, h in enumerate(hdr)}
ENT_EN, ENT_CN, ENT_PATH = collections.defaultdict(set), collections.defaultdict(set), {}
for r in rows:
    e = r[ix["*逻辑实体名称"]]
    if not e:
        continue
    e = str(e)
    ENT_PATH.setdefault(e, r[ix["*所属目录"]])
    if r[ix["数据属性英文名称"]]:
        ENT_EN[e].add(str(r[ix["数据属性英文名称"]]).strip().lower())
    cn = r[ix["数据属性中文名称"]] or r[ix["*逻辑属性名称"]]
    if cn:
        ENT_CN[e].add(str(cn).strip())

rs2 = list(openpyxl.load_workbook(OBJ, read_only=True).worksheets[0].iter_rows(values_only=True))
D = [dict(zip(rs2[0], r)) for r in rs2[1:] if r[0]]
L3_REG = {d["*L3"] for d in D}
L1S = collections.Counter(d["*L1"] for d in D)

TF_EN, T_DBS = {}, collections.defaultdict(set)
for x in S1:
    t = (x["数据库名"], x["表名"])
    T_DBS[x["表名"]].add(x["数据库名"])
    TF_EN[t] = TF_EN.get(t, set()) | {x["字段英文名"].strip().lower()}

SKEL = {"id", "create_time", "update_time", "create_user", "update_user", "sharding_flag",
        "del_flag", "delete_flag", "status", "remark", "remarks", "create_user_no", "update_user_no",
        "sort", "order_no", "is_deleted", "sync_timestamp", "last_update_time", "deleted", "editor",
        "createtm", "edittm"}


def _jac(A, B):
    A, B = set(A), set(B)
    return round(len(A & B) / len(A | B), 3) if (A | B) else 0.0


def jac_pair(table, ent, mode="skel"):
    A = set()
    for db in T_DBS.get(table, []):
        A |= TF_EN[(db, table)]
    B = set(ENT_EN.get(ent, set()))
    if mode == "skel":
        A, B = {f for f in A if f not in SKEL}, {f for f in B if f not in SKEL}
    return _jac(A, B)


# ================================================================ A 机械项
ck("A 机械", "行数对账 S1注释/S4判定/S4转S5/SP3终裁/L4表/属性明细",
   "(1377,76,12,12,16,1377)", (len(S1), len(S4), len(SP3_IN), len(SP3), len(L4), len(ATTR)),
   (len(S1), len(S4), len(SP3_IN), len(SP3), len(L4), len(ATTR)) == (1377, 76, 12, 12, 16, 1377))

fam_rows = sum(int(x["本批物理行数(3库)"]) for x in L4)
ck("A 机械", "L4 表「本批物理行数」合计 == 76 物理行", 76, fam_rows, fam_rows == 76)

cov = collections.defaultdict(list)
for x in L4:
    for t in x["物理表族"].split("、"):
        if t.strip():
            cov[t.strip()].append(x["L4逻辑实体"])
s4_tabs = {x["表英文名称"] for x in S4}
ck("A 机械", "76 物理表名 100% 被 L4 物理表族覆盖且无重复归属（禁 N:1）", "覆盖76/缺0/重复0",
   f"覆盖{len(set(cov) & s4_tabs)}/缺{len(s4_tabs - set(cov))}/重复{sum(1 for v in cov.values() if len(v) > 1)}",
   set(cov) == s4_tabs and all(len(v) == 1 for v in cov.values()))

nulls = sum(1 for x in ATTR for k in ("归属L3", "归属L4", "归属类型", "归属说明/引用口径") if not x[k].strip())
ck("A 机械", "属性明细 归属L3/L4/类型/说明 四列空值", 0, nulls, nulls == 0)

k1 = {(x["数据库名"], x["表名"], x["字段英文名"]) for x in S1}
k2 = {(x["数据库名"], x["表英文名称"], x["字段英文名"]) for x in ATTR}
ck("A 机械", "属性明细键集 == S1 键集（1377 行逐字段无增删）", "symdiff=0", len(k1 ^ k2), not (k1 ^ k2))

mism = []
for x in L4:
    cols = set()
    for t in x["物理表族"].split("、"):
        t = t.strip()
        if t:
            for db in T_DBS.get(t, []):
                cols |= TF_EN[(db, t)]
    if int(x["字段并集数"]) != len(cols):
        mism.append((x["L4逻辑实体"], x["字段并集数"], len(cols)))
ck("A 机械", "L4 表「字段并集数」逐行回字段源复算（15 个实 L4）", "15 行全等",
   [m for m in mism if m[0] != "不适用（出流程·EXCLUDE）"] or "0 不符",
   [m for m in mism if m[0] != "不适用（出流程·EXCLUDE）"] == [],
   "EXCLUDE 口径行声明 0／按表族并集为 49，属「不立实体」口径（观察 N3，不计错误）")

cc = collections.Counter(x["归属类型"] for x in ATTR)
ck("A 机械", "归属类型 5 值闭合且合计 == 1377", "429/308/281/128/231",
   f"业务{cc['业务属性']}/引用{cc['引用属性']}/审计{cc['审计属性']}/技术{cc['技术键/技术辅助']}/不挂载{cc['不挂载（时点副本·R-A35 A1）']}",
   sum(cc.values()) == 1377 and len(cc) == 5)

bad = []
for m, cp, exp in [("ic_channel_lock", "ic_channel_lock_his", 0),
                   ("ic_channel_lock_book", "ic_channel_lock_book_his", 0),
                   ("ic_sharing_ratio_brand", "ic_sharing_ratio_brand_his", 0),
                   ("ic_item_match", "ic_item_match_20240319", 1)]:
    for db in ("retail_isp_sub_db5", "retail_isp_sub_db8", "retail_isp_sub_db9"):
        A, B = TF_EN.get((db, m)), TF_EN.get((db, cp))
        if not A or not B:
            continue
        if len(A ^ B) != exp:
            bad.append((db, m, cp, len(A ^ B)))
ck("A 机械", "副本字段集对称差逐库独立复算（9 个 _his=0／快照=1）", "0 违例", bad or "0 违例", not bad,
   "3 族 × 3 库 _his 全 0；快照 db5 独有 sync_timestamp 1 个")

om = {(x["数据库名"], x["表英文名称"]): x for x in S4_OLD}
nm = {(x["数据库名"], x["表英文名称"]): x for x in S4}
chg = collections.Counter()
for k in om:
    for c in ("L3判定", "L4名称", "判定通道", "处置类(R-A21)", "判定依据"):
        if om[k][c] != nm[k][c]:
            chg[c] += 1
ck("A 机械", "基线 delta 申报属实：1b205f1→0e54011 的 L3判定/L4名称/判定通道 逐行零变更", "0/0/0",
   f"L3判定{chg['L3判定']}/L4名称{chg['L4名称']}/判定通道{chg['判定通道']}",
   chg["L3判定"] == chg["L4名称"] == chg["判定通道"] == 0,
   f"实际变更列：处置类 {chg['处置类(R-A21)']} 行、判定依据 {chg['判定依据']} 行（与交付 D0 申报一致）")

ck("A 机械", "自证件 63 条 0 FAIL + 审校单所述条数一致（R-3 计数漂移）", "63条/0FAIL",
   f"{len(SELF)}/{sum(1 for x in SELF if x['结果'] == 'FAIL')}",
   len(SELF) == 63 and all(x["结果"] == "PASS" for x in SELF))

a64 = [x for x in SELF if x["断言编号"] == "A6-4"][0]
real_size = os.path.getsize(f"{TASK}/产物/S5_审校意见单.md")
ck("A 机械", "自证件 A6-4 记录的字节数 == 现盘终态字节数", real_size, a64["实测值"],
   str(real_size) == a64["实测值"],
   f"自证记 {a64['实测值']}，终态 {real_size}：A6 测量点在 A8 回填占位符之前，属测量点缺陷（次要）")

# ================================================================ B 语义深检
# —— 面 1：SP3 终裁 12/12（本单第一优先，全量）
ck("B 语义·SP3", "SP3 终裁表名集 == S4 转S5 移交表名集", True,
   {x["表英文名称"] for x in SP3} == {x["表英文名称"] for x in SP3_IN},
   {x["表英文名称"] for x in SP3} == {x["表英文名称"] for x in SP3_IN})
ck("B 语义·SP3", "SP3 终裁 L3 全部命中 614 在册 L3 或申报新建", "⊆在册∪{渠道档案}",
   sorted({x["终裁L3"] for x in SP3} - L3_REG), {x["终裁L3"] for x in SP3} - L3_REG == {"渠道档案"})
ck("B 语义·SP3", "12 行覆盖 4 逻辑族 × 3 库", "4族×3库",
   collections.Counter(x["表英文名称"] for x in SP3), all(
       v == 3 for v in collections.Counter(x["表英文名称"] for x in SP3).values())
   and len({x["表英文名称"] for x in SP3}) == 4)
ck("B 语义·SP3", "终裁无「待裁/挂起/暂缓/待人工」措辞（SP3 终局要求）", 0,
   sum(1 for r in SP3 if re.search(r"待裁|挂起|暂缓|待人工", r["终裁L3"] + r["终裁L4"] + r["终裁状态"])),
   not any(re.search(r"待裁|挂起|暂缓|待人工", r["终裁L3"] + r["终裁L4"] + r["终裁状态"]) for r in SP3))

# —— 候选穷尽：SP3 依据是否回应 S4 移交候选 1-3
def cands(row):
    return [(v.split("｜")[1], v.split("｜")[-1].replace("jac=", ""))
            for k in ("候选1", "候选2", "候选3")
            for v in [row.get(k) or ""] if "｜" in v]


miss = []
for fam in ("ic_channel_info", "internet_jfmall_sku", "ic_reserve_book", "ic_channel_group_change"):
    for ent, val in cands([x for x in SP3_IN if x["表英文名称"] == fam][0]):
        if ent not in TXT[fam]:
            miss.append(f"{fam}→{ent}({val})")
ck("B 语义·SP3", "候选穷尽：SP3 依据逐族回应 S4 移交的全部 候选1-3", "0 漏答（或未回应项给出不采纳理由）",
   f"{len(miss)} 项未回应", not miss, "未回应：" + "；".join(miss))

# 双宿主并列族：SP3 是否正面裁决 S4 点名的两个宿主
for fam, hosts in [("ic_reserve_book", ["库存分配池", "渠道库存池关系"]),
                   ("ic_channel_group_change", ["店铺信息", "营销活动计划"])]:
    hit = [h for h in hosts if h in TXT[fam]]
    ck("B 语义·SP3", f"双宿主并列族 {fam}：SP3 依据正面回应 S4 点名的 2 个宿主", f"2/2 {hosts}",
       f"{len(hit)}/2 {hit}", len(hit) == 2,
       "S4 事由写「双宿主并列 top1 vs top2」，SP3 依据逐字未提两个宿主，改以「对象定义直证/业务主键对齐」另立论点 → 判定结论可站，但未闭合 S4 提出的争点（重大）")

# —— 张冠李戴：SP3-C1 把 S3 候选冠以「S4 两候选」
s4_rb = [e for e, _ in cands([x for x in SP3_IN if x["表英文名称"] == "ic_reserve_book"][0])]
cited = re.search(r"与 S4 两候选比较：([^；]+)", TXT["ic_reserve_book"]).group(1)
cited_ents = re.findall(r"([一-龥（）]{3,12})(?=（|jac=)", cited)
wrong = [e for e in cited_ents if e not in s4_rb]
ck("B 语义·SP3", "「与 S4 两候选比较」句内实体确为 S4 移交候选（禁张冠李戴）", f"⊆{s4_rb}",
   f"句内={cited_ents}", not wrong,
   f"SP3 把「{wrong[0] if wrong else ''}」与「订单预售预占结果」并称 S4 两候选；S4 实为 {s4_rb}——渠道现货锁库结果来自 S3 转S5 清单而非 S4。"
   f"且句内「订单预售预占结果 jac=0.481」取自全目录检索值，S4 该候选值为 0.368。主结论（否决两候选、L3 落渠道独享预留库存）不受影响，属指认来源错标（重大）")

# —— jac 全量复算（双口径）
JC = [
    ("SP3-A1", "ic_channel_info", "线上店铺销售渠道表", 0.222, "英文名复算（标注为「中文口径」）"),
    ("SP3-A1", "ic_channel_info", "百丽-深绘渠道映射信息", 0.059, "在册 L3 线上渠道族最强"),
    ("SP3-A1", "ic_channel_info", "电商渠道", 0.333, "全目录最强"),
    ("SP3-C1", "ic_reserve_book", "渠道现货锁库结果", 0.372, "英文名复算"),
    ("SP3-C1", "ic_reserve_book", "订单预售预占结果", 0.481, "全目录检索值"),
    ("SP3-C1", "ic_reserve_book", "渠道单仓锁库结果", 0.371, "同 L3 近邻"),
    ("SP3-B1", "internet_jfmall_sku", "主数据sku对应关系信息", 0.211, "不放行门对照"),
    ("SP3-B1", "internet_jfmall_sku", "商品SKU信息", 0.167, "不放行门对照"),
    ("SP3-D1", "ic_channel_group_change", "派单规则设置", 0.333, "近邻"),
    ("SP3-D1", "ic_channel_group_change", "渠道共享设置", 0.467, "近邻"),
    ("A7-9", "ic_sharing_ratio_brand", "分配池共享设置", 0.941, "属性集重合"),
    ("A7-13", "org_operate_organ", "运营组织架构表", 0.577, "属性集重合"),
]
for code, tab, ent, claim, label in JC:
    raw, skel = jac_pair(tab, ent, "raw"), jac_pair(tab, ent, "skel")
    hit = "raw" if abs(raw - claim) <= 0.002 else ("skel" if abs(skel - claim) <= 0.002 else None)
    ck("B 语义·数值", f"{code} {tab} vs {ent} 声明 {claim}", "任一正本口径可复现",
       f"raw={raw}/skel={skel}", hit is not None, f"{label}；命中口径={hit or '无'}")

# 中文口径真值
A_CN = {x["字段中名"].strip() for x in S1 if x["表名"] == "ic_channel_info" and x["数据库名"] == "retail_isp_sub_db5"}
cn_val = _jac(A_CN, ENT_CN.get("线上店铺销售渠道表", set()))
ck("B 语义·数值", "SP3-A1 标注「中文口径 jac=0.222」可用中文字段名复现", 0.222, cn_val, False,
   f"中文字段名口径实为 {cn_val}；0.222 实为骨架剔除后英文名口径 → 口径标签错写（次要，数值本身可复现）")

fam_xi = sorted([(jac_pair("ic_channel_info", e), e) for e, p in ENT_PATH.items()
                 if p.rstrip("/").endswith("/线上渠道") and ENT_EN.get(e)], reverse=True)
ck("B 语义·SP3", "SP3-A1「线上渠道族最强 = 百丽-深绘渠道映射信息 0.059」", "族内最强 0.059",
   f"{fam_xi[0][1]} {fam_xi[0][0]}", fam_xi[0][1] == "百丽-深绘渠道映射信息" and abs(fam_xi[0][0] - 0.059) <= 0.002,
   "族内前 3：" + "；".join(f"{e} {v}" for v, e in fam_xi[:3]))
allj = sorted([(jac_pair("ic_channel_info", e), e) for e in ENT_EN if ENT_EN[e]], reverse=True)
ck("B 语义·SP3", "SP3-A1「全目录最强 jac=0.333（电商渠道@财务管理）」", "0.333 @ 电商渠道",
   f"{allj[0][1]} {allj[0][0]}", allj[0][1] == "电商渠道" and abs(allj[0][0] - 0.333) <= 0.002,
   "全目录前 3：" + "；".join(f"{e} {v}" for v, e in allj[:3]))

ck("B 语义·SP3", "SP3-A1「624 域内 6 个 L1 均无渠道档案类 L3 承载」", "应为「614 行 / 9 个 L1」",
   f"目录 {len(D)} 行 / L1 {len(L1S)} 个 / 零售下 L2 {len({d['*L2'] for d in D if d['*L1'] == '零售'})} 个",
   False, "两处数字均错：624→614；「6 个 L1」实为 9 个 L1，6 是「零售」下 L2 数。结论侧仍成立（见下条）")
xg = [d["*L3"] for d in D if d["*L2"] == "渠道管理"]
ck("B 语义·SP3", "「零售/渠道管理 下无渠道档案/销售渠道类 L3」（数字错不翻结论）", "0 同名 L3",
   f"{len(xg)} 个 L3：{'、'.join(xg)}", "渠道档案" not in xg, "对象缺位成立，SP3-A1 结论不受上条数字错影响")

ck("B 语义·SP3", "新建 L3「渠道档案」与在册 店铺信息 同在 L2=渠道管理（宿主并列自洽）", ("零售", "渠道管理"),
   sorted({(d["*L1"], d["*L2"]) for d in D if d["*L3"] == "店铺信息"}),
   ("零售", "渠道管理") in {(d["*L1"], d["*L2"]) for d in D if d["*L3"] == "店铺信息"})

# —— 面 2：L4 归并 16/16（全量）
dec = collections.Counter(x["L4决策"].split("（")[0] for x in L4)
legacy = sum(1 for x in L4 if x["L4决策"].startswith("沿用存量"))
ck("B 语义·L4", "L4 决策三态闭合（沿用/新建/不立）无待裁", "16/16", sum(dec.values()),
   sum(dec.values()) == 16 and not any("待" in x["L4决策"] for x in L4))
ck("B 语义·L4", "实 L4 数 = 15（在册沿用 5 + S4 定名新建 6 + SP3 终裁新建 4）", "(5,6,4)",
   (legacy, dec["新建"] - 4, 4), (legacy, dec["新建"] - 4, 4) == (5, 6, 4))
l3num = len({x["归属L3"] for x in L4 if x["归属L3"] != "不适用"})
ck("B 语义·L4", "每个实 L4 恰归 1 个 L3，L3 数 == 概念模型声明 7 对象", "15/15, 7 对象",
   f"{sum(1 for x in L4 if x['归属L3'] != '不适用')}/16, {l3num} 对象",
   l3num == 7 and sum(1 for x in L4 if x["归属L3"] != "不适用") == 15)
ck("B 语义·L4", "审校单 §七「沿用存量 11 个 L4」== §四「在册沿用 5」== L4 表实测", 5, legacy, legacy == 11,
   f"§七 写 11，§四与 L4 表实测均 {legacy}（差 6，S8 承接时以 5 为准，次要）")

# —— 面 3：属性归属 1377/1377（全量规则扫描）
l4of = {t.strip(): x["L4逻辑实体"] for x in L4 for t in x["物理表族"].split("、") if t.strip()}
live = [x for x in ATTR if not x["归属类型"].startswith("不挂载")]
selfref_all = sorted({f"{x['表英文名称']}.{x['字段英文名']}→{l4of.get(x['表英文名称'])}" for x in live
                      if x["归属类型"] == "引用属性"
                      and re.match(r"^([^.]+)\.", x["归属说明/引用口径"])
                      and re.match(r"^([^.]+)\.", x["归属说明/引用口径"]).group(1) == l4of.get(x["表英文名称"])})
# 自然键（本表主键/业务唯一键）被记为「引用属性」属错类：引用属性应指向「他处」出处
NATURAL = {("ic_channel_info", "channel_no"), ("ic_channel_group_head", "channel_group_no"),
           ("ic_cooperate_code_priority", "cooperate_code"),
           ("ic_merchant_assign_pool_rel", "merchant_code"), ("org_operate_organ", "operate_no")}
nat_bad = [s for s in selfref_all if tuple(s.split(".")[:2]) in NATURAL or
           (s.split(".")[0], s.split(".")[1].split("→")[0]) in NATURAL]
nat_bad = sorted({s for s in selfref_all
                  if (s.split(".")[0], s.split(".")[1].split("→")[0]) in NATURAL})
ck("B 语义·属性", "本表自然主键/唯一键未被记成「引用属性」（应归业务属性或技术键）", "0",
   len(nat_bad), not nat_bad, "；".join(nat_bad))
# 自指但「指向本 L4 的上级实例」者（父子/组内成员）属真引用，只登记
hier = sorted(set(selfref_all) - set(nat_bad))
ck("B 语义·属性", "层级/成员类自指引用（parent_no、组内 channel_group_no）真实存在", "登记不判错",
   f"{len(hier)} 项", True, "；".join(hier))

AUD = {"create_user", "create_time", "update_user", "update_time", "last_update_time",
       "create_timestamp", "update_user_id", "create_user_no", "update_user_no"}
mis_a = sorted({f"{x['表英文名称']}.{x['字段英文名']}" for x in live
                if x["字段英文名"].lower() in AUD and x["归属类型"] != "审计属性"})
mis_t = sorted({f"{x['表英文名称']}.{x['字段英文名']}" for x in live
                if x["字段英文名"].lower() in {"id", "md5_id", "sharding_flag", "operate_version_no",
                                               "sync_type", "sync_timestamp", "tenant_no"}
                and x["归属类型"] != "技术键/技术辅助"})
ck("B 语义·属性", "审计类字段分类无错位", "0", len(mis_a), not mis_a, "；".join(mis_a))
ck("B 语义·属性", "技术键类字段（id/md5_id/sharding_flag/sync_*）分类无错位", "0", len(mis_t),
   not mis_t, "；".join(mis_t))

# 状态/备注类字段：既未列审计也未列技术键，归「业务属性」——只登记，不判 FAIL
state_txt = sorted({f"{x['表英文名称']}.{x['字段英文名']}" for x in live
                    if x["字段英文名"].lower() in {"status", "remark", "remarks", "del_flag", "delete_flag", "order_no"}
                    and x["归属类型"] == "业务属性"})
ck("B 语义·属性", "状态/备注/删除标记类字段（status/remark/del_flag/order_no）归类", "见备注",
   f"{len(state_txt)} 行归「业务属性」", True,
   "status/del_flag 视业务语义、remark 视描述列归业务属性可接受；但同批 create_user_no 归审计、order_no 归业务，口径边界未成文，建议 S8 前补分类规则（观察 N6）")

tgt, raw_tgt = collections.Counter(), collections.Counter()
for x in live:
    if x["归属类型"] == "引用属性":
        seg = x["归属说明/引用口径"].split(".")[0].strip()
        raw_tgt[seg] += 1
        # 「分配池（L3 库存分配池）」这类带括注的写法，解析时取括注内名
        m = re.search(r"（([^）]+)）", seg)
        inner = re.sub(r"^L\d+\s*", "", m.group(1)).strip() if m and re.match(r"^L\d+", m.group(1)) else None
        tgt[inner if inner else seg.strip()] += 1
L4NAME = {x["L4逻辑实体"] for x in L4}
unres = {k: v for k, v in tgt.items() if k not in L4NAME and k not in L3_REG}
ck("B 语义·属性", "引用属性目标名可解析到在册 L4 或 614 在册 L3（S8 引用出处须可寻）", "0 不可解析",
   "、".join(f"{k}×{v}" for k, v in unres.items()) or "0", not unres,
   "「商品（电商）」「库存分配池」「品牌」「货品组织」均为 L3 对象名，可检索；其中 182 行指向 L3 而非 L4（见下条）")
l3mix = {k: v for k, v in tgt.items() if k in L3_REG}
ck("B 语义·属性", "引用属性目标名统一为 L4 实体名（禁混用 L3 对象名）", "0 混用",
   "、".join(f"{k}×{v}" for k, v in l3mix.items()) or "0", not l3mix,
   f"同列既有 L4 名（渠道档案信息×42、分组锁库信息×15…）又有 L3 名（{sum(l3mix.values())} 行）——S8「L5 引用出处」无统一取值域（次要）")
for k, v in raw_tgt.items():
    if k != k.strip() or "（" in k:
        pass
odd = {k: v for k, v in raw_tgt.items() if k not in L4NAME and k not in L3_REG and "（" in k}
ck("B 语义·属性", "引用出处名写法统一（无「短名（L3 全名）」式括注混写）", "0",
   "、".join(f"{k}×{v}" for k, v in odd.items()) or "0", not odd,
   "「分配池（L3 库存分配池）」把 L3 全名塞进括注，S8 直填前需归一（次要）")

# ================================================================ C 全局一致性
rels = len(re.findall(r"^\| \d+ \|", CONCEPT, re.M))
ck("C 全局", "概念模型关系条数 == 10 且与正文声明一致", "10/10",
   f"{rels}/声明{'10 条' in CONCEPT}", rels == 10 and "10 条" in CONCEPT)
aa = [l for l in CONCEPT.splitlines() if re.match(r"^\| \d+ \|", l) and ("归属" in l or "属于" in l)]
ck("C 全局", "AA-05：关系行内无「归属/属于」表述（对象间=关联非归属）", 0, len(aa), not aa)
sec1 = CONCEPT.split("## 一、")[1].split("## 二、")[0]
cm_l3 = [l.split("|")[1].strip() for l in sec1.splitlines()
         if l.startswith("|") and not l.startswith("|---") and "L3 业务对象" not in l]
l4_l3 = sorted({x["归属L3"] for x in L4 if x["归属L3"] != "不适用"})
ck("C 全局", "概念模型 §一 声明的 7 对象 == L4 表归属 L3 集合（同族归并一致）", "集合相等",
   f"概念模型 {len(cm_l3)} 个：{'、'.join(cm_l3)}；L4表 {len(l4_l3)} 个",
   sorted(cm_l3) == l4_l3 and len(cm_l3) == 7,
   "两侧逐名相同" if sorted(cm_l3) == l4_l3 else f"差异：{set(cm_l3) ^ set(l4_l3)}")

newL4 = [x for x in L4 if x["L4决策"].startswith("新建")]
# 模板契约：L4L5 模版 12 列无「数据库名」列 → 行数按物理表名去重计（快照按交付结论并入主表，不单独出行）
tpl = openpyxl.load_workbook(f"{BASE}/04_知识/官方模板原件/业务目录L4L5变更申请模版.xlsx", read_only=True)
TPL_COLS = [c for c in next(tpl["变更申请明细"].iter_rows(values_only=True)) if c]
has_db = any("数据库" in str(c) for c in TPL_COLS)
tables = sorted({t.strip() for x in newL4 for t in x["物理表族"].split("、") if t.strip()}
                - {"ic_item_match_20240319"})
l4_rows_tpl = len(tables)
biz = [x for x in ATTR if x["归属类型"] == "业务属性"]
l5_keys = {(x["表英文名称"], x["字段英文名"]) for x in biz}
dup3 = len(biz) - len(l5_keys)
cap_tpl = 1 + l4_rows_tpl + len(l5_keys)
m1 = re.search(r"L4 新增\**：(\d+) 个 L4.*?得 \*\*(\d+) 行", REVIEW)
m2 = re.search(r"合计上限\**：(\d+) 行", REVIEW)
memo_l4, memo_cap = int(m1.group(2)) if m1 else None, int(m2.group(1)) if m2 else None

ck("C 全局", "模板契约：L4L5 变更申请模版无「数据库名」列", "无库列",
   f"{len(TPL_COLS)} 列 / 含库列={has_db}", not has_db, "；".join(map(str, TPL_COLS)))
ck("C 全局", "交付评论「L4 新增 12 行」== 模板口径（表名去重，快照不单独出行）", 12, l4_rows_tpl,
   l4_rows_tpl == 12,
   f"{len(newL4)} 个新 L4 → 物理表名 {len(tables) + 1} 个，扣快照 1 → {l4_rows_tpl}")
ck("C 全局", "交付评论「L5 新增 429 行」== 模板口径（按物理表+字段去重）", 429, len(l5_keys),
   False, f"429 是逐库行数；模板无库列，去库后 {len(l5_keys)} 行（跨库完全重复 {dup3} 行）")
ck("C 全局", "审校意见单 §四「L4 新增 37 行 / 合计上限 467 行」== 模板口径", "12 / ≤499",
   f"{memo_l4} / {memo_cap}", False,
   f"§四把 12 个表名按 3 库展开成 {memo_l4} 行（同段又声明 _his 9 行不产行，口径自相矛盾），上限 {memo_cap} 同样按库展开；"
   f"模板口径应为 1 + 12 + {len(l5_keys)} = {cap_tpl}。两处均未越 499，分卷结论不变（重大）")
ck("C 全局", "交付评论与同 commit 产物容量数字自洽（评论 442 vs 审校单 467）", "0 处异值",
   f"评论 442 / 审校单 {memo_cap} / 模板口径 {cap_tpl}", False,
   "评论用「12 行 L4（去库）+ 429 行 L5（逐库）」两个不同口径相加；审校单用「37 行 L4 + 429 行 L5」全按库展开。两处口径互斥且都非纯模板口径（重大）")

# 审校单 R2 与 SP3-C1 的「S4 两候选」名单/数值是否可在两移交件中对上
s3 = list(csv.DictReader(io.StringIO(blob(BL_S1, f"{TASK}/产物/S3_转S5终裁清单.csv").decode("utf-8-sig"))))
s3rb = [x for x in s3 if x["逻辑表名"] == "ic_reserve_book"][0]
s3pairs = [(p[1], next((q.replace("S_attr=", "") for q in p if q.startswith("S_attr=")), "?"))
           for k in ("候选1", "候选2") for x in [s3rb.get(k) or ""] if "｜" in x
           for p in [x.split("｜")]]
r2 = re.search(r"S4 候选：([^|]+)\|", REVIEW).group(1).strip()
ck("C 全局", "审校单 R2「S4 候选：渠道现货锁库结果(0.368)／订单预售预占结果(0.341)」可在移交件对上",
   f"S4={[(e, v) for e, v in cands([x for x in SP3_IN if x['表英文名称'] == 'ic_reserve_book'][0])]}; S3={s3pairs}",
   r2, False,
   "两者均错位：渠道现货锁库结果 是 S3 候选1（S_attr=0.372，非 0.368 也非 S4 候选）；"
   "订单预售预占结果 在 S4 的值是 0.368（0.341 属 S3 候选2「订单单仓预占结果」）——"
   "R2 把 S3 的两个实体名与 S4/SP3 的数值交叉配对，且 订单单仓→订单预售 改了名（事实错）")

# 否决理由的判别力：用「本表无订单号」否决一个本身也没有订单字段的实体
ordr = sorted({f for e in ("订单预售预占结果",) for f in ENT_EN.get(e, set())
               if any(k in f for k in ("order", "bill", "occupy", "presale"))})
ck("B 语义·SP3", "SP3-C1 否决「订单预售预占结果」的理由具判别力（该候选自身也无订单号类字段）", "理由应能区分两表",
   f"候选实体 order/bill 类字段={ordr or '无'}", bool(ordr),
   "SP3 以「本表无订单号/订单类型/预占单号」否决该候选，但该候选实体在册 15 个属性里同样无 order/bill 类字段 → "
   "所述判别项对两表同时成立，不能作为否决理由（判据无力，结论可另循「对象定义直证」维持）")

# 主语/同名异义：ic_reserve_book.channel_no 中名「渠道组编码」却被归到「渠道档案信息（渠道编码）」
rb_ref = sorted({x["归属说明/引用口径"] for x in ATTR
                 if x["表英文名称"] == "ic_reserve_book" and x["字段英文名"] == "channel_no"})
grp_ref = sorted({x["归属说明/引用口径"] for x in ATTR
                  if x["字段英文名"] == "channel_group_no" and x["归属类型"] == "引用属性"})
ck("B 语义·属性", "字段中名与引用目标语义一致：ic_reserve_book.channel_no「渠道组编码」应引渠道组/店铺组，非渠道档案",
   f"应⊆{grp_ref}", rb_ref, not any("渠道档案信息" in r for r in rb_ref),
   "同批 ic_reserve_group_head/info、ic_channel_group_* 的「店铺组编号」统一引「分组锁库信息」；"
   "本表同一概念的「渠道组编码」却引「渠道档案信息.channel_no（渠道编码）」——同一份产物内同概念两处不同归属（重大）。"
   "审校单 O6 已识别「同名异义」但只在概念模型加了「渠道（组）」括注，L5 归属行未同步")

# 交付评论 §六 对 886f3c9 的自述（「其中写的是 8 对象／1381 行属性／58 断言」）
old_cm = blob("886f3c9", f"{TASK}/产物/S5_概念模型_零售ISP.md").decode("utf-8")
old_at = list(csv.DictReader(io.StringIO(blob("886f3c9", f"{TASK}/产物/S5_属性级归属明细.csv").decode("utf-8-sig"))))
old_sf = list(csv.DictReader(io.StringIO(blob("886f3c9", f"{TASK}/审计/S5_自证件_快速版.csv").decode("utf-8-sig"))))
same_cm = hashlib.md5(blob("886f3c9", f"{TASK}/产物/S5_概念模型_零售ISP.md")).hexdigest() == \
          hashlib.md5(blob(REV, f"{TASK}/产物/S5_概念模型_零售ISP.md")).hexdigest()
ck("C 全局", "评论 §六「886f3c9 写的是 8 对象／1381 行」== 该 commit 产物实测", "8对象/1381行/58断言",
   f"概念模型{'7 对象（与 20ef21c 逐字节相同）' if same_cm else '有差异'}／属性明细 {len(old_at)} 行／自证件 {len(old_sf)} 条",
   False,
   "8 对象／1381 行只存在于 886f3c9 的 **commit 标题**，其产物件当时已是 7 对象／1377 行（概念模型与终稿逐字节相同）；"
   "58 断言属实（自证件 58→63）。据此提醒 lead 无需按 8/1381 复核下游，但该自述本身失实")

# 自证件展示质量：期望值==实测值 的行（读者无法从行内判断断言是否真校验）
same_ev = [x["断言编号"] for x in SELF if x["期望值"].strip() == x["实测值"].strip()]
ck("A 机械", "自证件「期望值」列与「实测值」列非同值（否则行内无法自证）", "0 行",
   f"{len(same_ev)} 行：{'、'.join(same_ev[:12])}{'…' if len(same_ev) > 12 else ''}",
   not same_ev, "核实后均非恒真（已对 B6-4 做破坏注入实测转红），但两列同值使自证件在行内失去可证性（次要）")

# 可失败性覆盖：9 类注入命中的断言 / B 组 30 条
inj = rd(f"{TASK}/审计/S5_可失败性实证_快速版.csv")
hitids = {c.strip() for x in inj for c in re.split(r"[；;]", x["命中断言"]) if c.strip()}
BIDS = {"B0-1", "B0-2", "B1-1", "B1-2", "B1-3", "B1-4", "B1-5", "B1-6", "B2-1", "B2-2", "B2-3",
        "B2-4", "B2-5", "B2-6", "B2-7", "B3-1", "B3-2", "B3-3", "B4-1", "B4-2", "B4-3", "B4-4",
        "B4-5", "B5-1", "B5-2", "B5-3", "B6-1", "B6-2", "B6-3", "B6-4"}
ck("A 机械", "可失败性覆盖：9 类注入命中断言数 / verify 断言总数", "覆盖全部或声明覆盖边界",
   f"{len(hitids & BIDS)}/{len(BIDS)}", False,
   f"未覆盖 {len(BIDS - hitids)} 条：{'、'.join(sorted(BIDS - hitids))}——交付称「9 类注入 9/9 转红」成立，但 20/30 条断言未经反例检验（次要）")

p = f"{OUT}/抽检记录_MUL-196.csv"
with open(p, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["抽检桶", "对象/检查项", "交付声明(期望)", "QC实测", "判定", "备注"])
    w.writeheader()
    w.writerows(R)
nf = sum(1 for x in R if x["判定"] == "FAIL")
print(f"[QC] 复算 {len(R)} 条：PASS {len(R) - nf}／FAIL {nf}")
for x in R:
    if x["判定"] == "FAIL":
        print(f"  FAIL [{x['抽检桶']}] {x['对象/检查项']} | 期望 {x['交付声明(期望)']} | 实测 {x['QC实测']}")
print(p)
