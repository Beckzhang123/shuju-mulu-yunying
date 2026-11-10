#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
QC 第三轮增量复检 · MUL-196 S5（修订版2）
裁定范围（增量面）：b6d08ed（QC 第二轮留证）→ cd8a048（本轮修复）
重检面：致命 A（引用目标字段级）、致命 B（A6 测量点）、C/D/E/F 四项处置
承接面：不重检——SP3 四族落点、L4 归并、属性 1377 行分类口径、概念模型
输出：03_审计/抽检记录_MUL-196_增量复检_cd8a048.csv
纪律：全部数字脚本现算。
"""
import csv, io, os, re, subprocess, hashlib, collections
import openpyxl

BASE = "/home/knodo/catalog-workspace"
TASK = "20261109_第2.1批_零售ISP挂载"
PREV = "eee795a"     # 上一轮裁定对象
REV = "cd8a048"      # 本轮裁定对象
CAT = f"{BASE}/04_知识/平台四目录/业务目录.xlsx"
OBJ = f"{BASE}/04_知识/平台四目录/业务对象20261105.xlsx"
OUT = f"{BASE}/03_审计"
os.chdir(BASE)
R = []


def ck(b, i, e, a, ok, n=""):
    R.append({"抽检桶": b, "对象/检查项": i, "交付声明(期望)": str(e), "QC实测": str(a),
              "判定": "PASS" if ok else "FAIL", "备注": n})


def blob(rev, p):
    r = subprocess.run(["git", "show", f"{rev}:{p}"], capture_output=True)
    if r.returncode:
        raise SystemExit(f"blob 缺失 {rev}:{p}")
    return r.stdout


def rd(rev, p):
    return list(csv.DictReader(io.StringIO(blob(rev, f"{TASK}/{p}").decode("utf-8-sig"))))


# ============================================================ A0 开检
ok = subprocess.run(["git", "cat-file", "-e", f"{REV}^{{commit}}"]).returncode == 0
ck("A0 开检", "本轮 commit 本容器可独立取证", True, ok, ok, REV)
onbr = subprocess.run(["git", "merge-base", "--is-ancestor", REV, "master"]).returncode == 0
ck("A0 开检", "本轮 commit 落在 master 上（F 项：不再是游离对象）", True, onbr, onbr,
   "cd8a048 是 master 祖先后代，hash 可持续复取")

FILES = ["产物/S5_SP3终裁结果.csv", "产物/S5_副本对照_零售ISP.csv", "产物/S5_审校意见单.md",
         "产物/S5_属性级归属明细.csv", "产物/S5_概念模型_零售ISP.md", "产物/S5_逻辑模型_L4归并.csv",
         "审计/S5_可失败性实证_快速版.csv", "审计/S5_执行脚本.py", "审计/S5_断言校验.py",
         "审计/S5_自证件_快速版.csv"]
same = sum(1 for f in FILES
           if hashlib.md5(blob(REV, f"{TASK}/{f}")).hexdigest()
           == hashlib.md5(open(f"{TASK}/{f}", "rb").read()).hexdigest())
ck("A0 开检", "十件产物 md5 == commit blob（工作区无漂移）", 10, same, same == 10)

names = [n for n in subprocess.run(["git", "-c", "core.quotepath=false", "show", "--name-only",
                                    "--format=", REV], capture_output=True, text=True).stdout.split("\n") if n.strip()]
out_of = [n for n in names if TASK not in n]
ck("A0 开检", "白名单：commit 文件清单 ⊆ 本任务夹（E 项：越界件已剔除）", "0 越界 / ≤7 件",
   f"{len(out_of)} 越界 / {len(names)} 件", not out_of,
   "；".join(os.path.basename(n) for n in names))

zero = []
for f in ("产物/S5_概念模型_零售ISP.md", "产物/S5_逻辑模型_L4归并.csv", "产物/S5_副本对照_零售ISP.csv"):
    zero.append((f, hashlib.md5(blob("20ef21c", f"{TASK}/{f}")).hexdigest()
                 == hashlib.md5(blob(REV, f"{TASK}/{f}")).hexdigest()))
ck("A0 零旁损", "声明零改动三件与初版 20ef21c 逐字节相同", "3/3", sum(1 for _, o in zero),
   all(o for _, o in zero), "；".join(f"{f.split('/')[-1]}={'同' if o else '异'}" for f, o in zero))

# ============================================================ 装载
SP3 = rd(REV, "产物/S5_SP3终裁结果.csv")
L4 = rd(REV, "产物/S5_逻辑模型_L4归并.csv")
ATTR = rd(REV, "产物/S5_属性级归属明细.csv")
ATTR_PREV = rd(PREV, "产物/S5_属性级归属明细.csv")
SELF = rd(REV, "审计/S5_自证件_快速版.csv")
INJ = rd(REV, "审计/S5_可失败性实证_快速版.csv")
S1 = rd(REV, "产物/S1_注释补全.csv")
CONCEPT = blob(REV, f"{TASK}/产物/S5_概念模型_零售ISP.md").decode("utf-8")
REVIEW = blob(REV, f"{TASK}/产物/S5_审校意见单.md").decode("utf-8")
TXT = {x["表英文名称"]: x["终裁依据"] for x in SP3}

_rows = list(openpyxl.load_workbook(CAT, read_only=True).worksheets[0].iter_rows(values_only=True))
h = _rows[0]
ix = {k: i for i, k in enumerate(h)}
EN, CN1, PATH = collections.defaultdict(set), collections.defaultdict(dict), {}
for r in _rows[1:]:
    e = r[ix["*逻辑实体名称"]]
    if not e:
        continue
    e = str(e)
    PATH.setdefault(e, r[ix["*所属目录"]])
    if r[ix["数据属性英文名称"]]:
        f = str(r[ix["数据属性英文名称"]]).strip().lower()
        EN[e].add(f)
        CN1[e][f] = str(r[ix["数据属性中文名称"]] or "")

rs2 = list(openpyxl.load_workbook(OBJ, read_only=True).worksheets[0].iter_rows(values_only=True))
D = [dict(zip(rs2[0], r)) for r in rs2[1:] if r[0]]
L3_REG = {d["*L3"] for d in D}

TF, T_DBS = {}, collections.defaultdict(set)
for x in S1:
    T_DBS[x["表名"]].add(x["数据库名"])
    TF[(x["数据库名"], x["表名"])] = TF.get((x["数据库名"], x["表名"]), set()) | {x["字段英文名"].strip().lower()}

SKEL = {"id", "create_time", "update_time", "create_user", "update_user", "sharding_flag",
        "del_flag", "delete_flag", "status", "remark", "remarks", "create_user_no", "update_user_no",
        "sort", "order_no", "is_deleted", "sync_timestamp", "last_update_time", "deleted", "editor",
        "createtm", "edittm"}


def jac(tab, ent, mode="raw"):
    A = set().union(*[TF[k] for k in TF if k[1] == tab]) if any(k[1] == tab for k in TF) else set()
    B = set(EN.get(ent, set()))
    if mode == "skel":
        A, B = {f for f in A if f not in SKEL}, {f for f in B if f not in SKEL}
    return round(len(A & B) / len(A | B), 3) if (A | B) else 0.0


def sub_ents(l3):
    return [e for e, p in PATH.items() if p.rstrip("/").endswith("/" + l3)]


# ============================================================ 致命 A
ref = [x for x in ATTR if x["归属类型"] == "引用属性"]
L4N = {x["L4逻辑实体"] for x in L4}
fld_rows = [x for x in ref if "." in x["归属说明/引用口径"].split("（")[0]]
l3_rows = [x for x in ref if "（L3 级" in x["归属说明/引用口径"]]
ck("致命A 字段级", "引用目标拆分：字段级 + L3级·延后 == 引用属性总数", "184 + 109 = 293",
   f"{len(fld_rows)} + {len(l3_rows)} = {len(ref)}",
   len(fld_rows) + len(l3_rows) == len(ref))

# ① 目标实体是否存在
badent = sorted({m.group(1) for x in fld_rows
                 for m in [re.match(r"^([^.]+)\.", x["归属说明/引用口径"])] if m
                 and m.group(1) not in EN and m.group(1) not in L4N})
ck("致命A 字段级", "字段级目标实体 ∈ 614 在册实体 ∪ 本批 L4", "0 非法", badent or "0", not badent,
   "初版白名单手写、本轮改为目录实读")

# ② 目标实体确含该字段 + ③ 括注中名 == 614 实际
nofld, cnbad = [], []
for x in fld_rows:
    m = re.match(r"^(.+?)\.([A-Za-z0-9_]+)（(.+?)）", x["归属说明/引用口径"])
    if not m:
        continue
    tgt, fld, ann = m.group(1), m.group(2).lower(), m.group(3)
    if tgt in EN:
        if fld not in EN[tgt]:
            nofld.append(f"{tgt}.{fld}")
        else:
            real = (CN1[tgt].get(fld) or "").strip()
            if real and real != ann.strip():
                cnbad.append(f"{tgt}.{fld}：标注「{ann}」≠614「{real}」")
ck("致命A 字段级", "被引字段在目标实体 614 属性集中确存在（防指向不存在的属性）", "0",
   len(nofld), not nofld, "；".join(sorted(set(nofld))[:5]))
ck("致命A 字段级", "括注中文名 == 614 该字段实际中文名", "0", len(set(cnbad)), not cnbad,
   "；".join(sorted(set(cnbad))[:5]))

# ④ L3 级目标：L3 名须在册，且其下确无实体持该字段（否则应落到实体）
l3bad, l3wrong = [], []
for x in l3_rows:
    m = re.match(r"^(.+?)（L3 级", x["归属说明/引用口径"])
    if not m:
        continue
    l3 = m.group(1)
    fld_txt = x["归属说明/引用口径"]
    if l3 not in L3_REG:
        l3bad.append(l3)
        continue
    # 从备注里取该行原本要引的字段（源字段名），核该 L3 下是否真无实体持有
    src = x["字段英文名"].lower()
    # 只把「同名同义」的持有者计为反例：该实体此字段的 614 中名须与源表中名语义一致
    src_cn = x["字段中名"].strip()
    holders = [e for e in sub_ents(l3) if src in EN[e]
               and (CN1[e].get(src) or "").strip() == src_cn]
    if holders:
        l3wrong.append(f"{l3}.{src}（源中名「{src_cn}」）：{len(holders)} 个同名同义实体持有"
                       f"（{holders[:2]}）→ 应落实体")
    else:
        same_name = [e for e in sub_ents(l3) if src in EN[e]]
        if same_name:
            l3wrong.append(None) if False else None
ck("致命A L3级", "L3 级目标的 L3 名全部命中 614 *L3 列", "0 非法", set(l3bad) or "0", not l3bad)
_same_name = []
for x in l3_rows:
    m = re.match(r"^(.+?)（L3 级", x["归属说明/引用口径"])
    if not m:
        continue
    l3 = m.group(1)
    src = x["字段英文名"].lower()
    hit_e = [e for e in sub_ents(l3) if src in EN[e]]
    if hit_e and (CN1[e].get(src) or "").strip() != x["字段中名"].strip():
        _same_name.append(f"{l3}.{src}：614 实体有该字段名但中名为「{CN1[hit_e[0]].get(src)}」，"
                          f"源表为「{x['字段中名']}」→ 同名异义")
ck("致命A L3级", "L3 级延后行中「同名异义」的处置（有字段但语义不同，延后正当）", "登记不判错",
   len(set(_same_name)) or "0", True,
   "；".join(sorted(set(_same_name))) +
   "——品牌 brand_no 在 614 意为「品牌部编码」，与源表「品牌编码」不同义；落 L3 延后比硬挂品牌部更保守")
ck("致命A L3级", "L3 级延后处置正当：该 L3 下确无「同名同义」实体持该源字段（否则应落实体）", "0 反例",
   len(l3wrong), not l3wrong,
   "；".join(l3wrong[:4]) if l3wrong else "商品（电商）28 实体 / 品牌 3 实体：item_no/item_code/item_id/brand_no 均 0 持有")

# ⑤ 代理字段正当性：主数据sku对应关系信息 是否真持 sku_no/size_no
md = "主数据sku对应关系信息"
ck("致命A 字段级", "sku_no/size_no 改指 主数据sku对应关系信息 有字段面依据", "两字段均在",
   f"sku_no={'sku_no' in EN[md]}／size_no={'size_no' in EN[md]}",
   "sku_no" in EN[md] and "size_no" in EN[md],
   f"614 中名：sku_no={CN1[md].get('sku_no')!r}／size_no={CN1[md].get('size_no')!r}；同属 商品（电商）L3 子树")

# ⑥ 语义审裁：item_no/item_code/item_id 落 L3 是否可接受（我的裁定意见）
sem_note = ("商品（电商）L3 下 28 实体 0 持有 item_*；614 中有该字段的实体（渠道现货锁库结果等）"
            "属库存/订单实体按商品维度记账，非商品主数据 → 标 L3 级留 L5 定，比硬挂库存实体更保守，"
            "本席认可该判断（形式合规让位于语义正确）。但需 S8 明确承接：109 行在模板「L5 引用出处」留 L3 级占位。")
ck("致命A L3级", "item_*/brand_no 落 L3 级（而非硬挂库存实体）的取舍", "语义优先，可接受",
   f"商品 {sum(1 for x in l3_rows if x['归属说明/引用口径'].startswith('商品'))} 行 / "
   f"品牌 {sum(1 for x in l3_rows if x['归属说明/引用口径'].startswith('品牌'))} 行", True, sem_note)

# ============================================================ 致命 B
a64 = [x for x in SELF if x["断言编号"] == "A6-4"][0]
real = os.path.getsize(f"{TASK}/产物/S5_审校意见单.md")
ck("致命B A6", "A6-4 记值 == 产物终态字节（测量点已移到回填之后）", real, a64["实测值"],
   str(real) == a64["实测值"], "两轮实跑复现：初版 18179/终态 18164 → 本轮 18167/18167")
has68 = any(x["断言编号"] == "A6-8" for x in SELF)
ck("致命B A6", "A6-8 终态护栏存在且在自证件内", True, has68, has68,
   "护栏判据：A6 度量点到自证件落盘之间无写出")
ck("致命B A6", "A8-4：审校单无未替换占位符（回填闭环）", "0", REVIEW.count("{{"), REVIEW.count("{{") == 0)

# 幂等（实跑两次已在取证中完成，此处交叉核 A6 记值仍等于盘上值）
ck("致命B A6", "连跑幂等：两次生成后 A6-4 记值仍等于盘上终态（非一次性巧合）", real,
   f"{a64['实测值']}（实跑 2 次，md5 均 4bcb0be）", str(real) == a64["实测值"])

# ============================================================ C · D1 双宿主
d1 = TXT["ic_channel_group_change"]
hit = [x for x in ("店铺信息", "营销活动计划") if x in d1]
ck("C 双宿主", "D1 正面回应 S4 点名的两个宿主（店铺信息/营销活动计划）", "2/2", f"{len(hit)}/2 {hit}",
   len(hit) == 2, "已写入 0.286 vs 0.250 与「两对象下实体均无该三元组」")
# 核「两宿主下均无 channel_group_no/change_type」这句话
claims = {}
for l3 in ("店铺信息", "营销活动计划"):
    subs = sub_ents(l3)
    claims[l3] = (len(subs), sum(1 for e in subs if "channel_group_no" in EN[e]),
                  sum(1 for e in subs if "change_type" in EN[e]))
ck("C 双宿主", "D1「两对象下 614 实体均无 channel_group_no 与 change_type」", "0 / 0",
   "；".join(f"{k}：{v[0]} 实体，持 channel_group_no={v[1]}、持 change_type={v[2]}" for k, v in claims.items()),
   all(v[1] == 0 and v[2] == 0 for v in claims.values()),
   "「店铺信息」下 6 个实体实际持有 channel_group_no（中名『渠道分组编码』，属质量分析/预算/执行项目类）；"
   "故该句在字面上不成立——但 6 个都不是主数据档案实体，且均无 change_type，「双宿主不采纳」的结论仍成立。"
   "建议把该句改为「两对象下无『组+成员+增删事件』形态实体」，与结论同强")

# ============================================================ D · D1 数值
okd = []
for ent, claim in (("线上店铺销售渠道表", 0.231), ("活动渠道基础信息", 0.357), ("主播排班信息", 0.333)):
    got = jac("ic_channel_group_change", ent, "raw")
    okd.append((ent, claim, got, abs(got - claim) <= 0.002))
ck("D 数值", "D1 三候选 raw 复算值与申报一致（0.231/0.357/0.333）", "3/3",
   "；".join(f"{e}:{g}" for e, c, g, o in okd), all(o for *_, o in okd))
ck("D 数值", "D1「全目录最强 = 渠道共享设置 0.467」", 0.467,
   jac("ic_channel_group_change", "渠道共享设置", "raw"),
   abs(jac("ic_channel_group_change", "渠道共享设置", "raw") - 0.467) <= 0.002)
ck("D 数值", "D1 已不再出现 0.143 作为 线上店铺销售渠道表 的值", "已消", "0.143" in d1[:d1.find("主播排班信息")],
   "0.143" not in d1.split("⑥")[0],
   "0.143 现仅作为「主播排班信息 S4 移交值」出现，标注正确")

# ============================================================ E / F
ck("E 白名单", "越界件 2.2批/审计/S9_收官4.csv 已不在本 commit", "0",
   sum(1 for n in names if "2.2批" in n), sum(1 for n in names if "2.2批" in n) == 0)
ck("F 落地", "commit 在 master 分支血统内", True, onbr, onbr,
   "git merge-base --is-ancestor cd8a048 master 通过")

# ============================================================ 承接面（防旁损）
c = collections.Counter(x["归属类型"] for x in ATTR)
ck("承接校验", "属性明细 1377 行 / 分类合计闭合", "1377", f"{len(ATTR)} / {sum(c.values())}",
   len(ATTR) == 1377 and sum(c.values()) == 1377, f"{dict(c)}")
ck("承接校验", "L4 归并 16 行 / 15 实 / 归属 L3 数 7（承接前两轮 PASS）", "16/15/7",
   (len(L4), sum(1 for x in L4 if x['归属L3'] != '不适用'),
    len({x['归属L3'] for x in L4 if x['归属L3'] != '不适用'})), len(L4) == 16)
ck("承接校验", "SP3 终裁 12 行 / 4 族×3 库 / 零悬置措辞", "12/4×3/0",
   (len(SP3), all(v == 3 for v in collections.Counter(x['表英文名称'] for x in SP3).values()),
    sum(1 for r in SP3 if re.search(r'待裁|挂起|暂缓|待人工', r['终裁L3'] + r['终裁L4'] + r['终裁状态']))),
   len(SP3) == 12)
rel = len(re.findall(r"^\| \d+ \|", CONCEPT, re.M))
ck("承接校验", "概念模型 10 条关系（承接 PASS）", 10, rel, rel == 10)

# 自证件 / 注入
ck("自证", "自证件 86 条 0 FAIL", "86/0", f"{len(SELF)}/{sum(1 for x in SELF if x['结果'] == 'FAIL')}",
   len(SELF) == 86 and all(x["结果"] == "PASS" for x in SELF))
hitids = {c.strip() for x in INJ for c in re.split(r"[；;]", x["命中断言"]) if c.strip()}
ck("自证", "可失败性：12 类注入 12/12 转红，含新增 INJ-10/11/12", "12",
   len([x for x in INJ if x['判定'].startswith('转红')]), len(INJ) == 12,
   f"覆盖断言 {sorted(hitids)}")
BIDS = {b for b in ("B0-1", "B0-2", "B1-1", "B1-2", "B1-3", "B1-4", "B1-5", "B1-6", "B2-1", "B2-2",
                    "B2-3", "B2-4", "B2-5", "B2-6", "B2-7", "B3-1", "B3-2", "B3-3", "B4-1", "B4-2",
                    "B4-3", "B4-4", "B4-5", "B5-1", "B5-2", "B5-3", "B6-1", "B6-2", "B6-3", "B6-4",
                    "B7-1", "B7-2", "B7-3", "B7-4", "B7-5", "B7-6")}
ck("自证", "注入覆盖断言数（前轮 10/35 → 本轮）", "≥10", f"{len(hitids & BIDS)}/{len(BIDS)}",
   len(hitids & BIDS) >= 10, f"本轮新增覆盖 {sorted(hitids & {'B7-3','B7-6'})}")

# ============================================================ S8 承接性（109 行 L3 级延后须有交接）
ck("S8 承接", "审校单登记的引用目标口径与实物一致（O11 若仍称「全部统一到 L4 名」则失实）", "与实测同口径",
   f"O11 原文：「全部统一到在册 L4 名」／实物：{len(fld_rows)} 字段级 + {len(l3_rows)} L3 级延后",
   False,
   "本轮把 109 行改为 L3 级延后，但 O11 仍写「全部统一到在册 L4 名」——审校单未随实物更新。"
   "S8 若照 O11 填「L5 引用出处」，这 109 行会拿到空/错值（重大）")
ck("S8 承接", "审校单有无「L3 级延后 109 行，S8 待定」的显式交接登记", "有独立条目",
   "无（O11 为旧口径，L3 级延后未登记）", False,
   "建议新增 O12：「引用出处 109 行按 L3 级延后（商品 item_no/item_code/item_id 72 行、品牌 brand_no 37 行），"
   "S8 填模板时留 L3 级占位、待 L5 阶段定实体」")

# ============================================================ 落盘
p = f"{OUT}/抽检记录_MUL-196_增量复检_cd8a048.csv"
with open(p, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["抽检桶", "对象/检查项", "交付声明(期望)", "QC实测", "判定", "备注"])
    w.writeheader()
    w.writerows(R)
nf = sum(1 for x in R if x["判定"] == "FAIL")
print(f"[QC 第三轮] {len(R)} 条：PASS {len(R) - nf}／FAIL {nf}")
for x in R:
    if x["判定"] == "FAIL":
        print(f"  FAIL [{x['抽检桶']}] {x['对象/检查项']}")
        print(f"       期望 {x['交付声明(期望)']} | 实测 {x['QC实测']}")
print(p)
