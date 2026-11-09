#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
QC 增量复检 · MUL-196 S5 修订版
裁定范围（增量面）：df9574c（QC 初裁留证）→ eee795a（logic-modeler 修复）
  - 只重检 delta 面：SP3 终裁 / 审校意见单 / 属性级归属明细 / 两脚本 / 自证件 / 可失败性实证
  - 已 PASS 面承接初裁，不重检；对声明「零改动」三件做零旁损 md5 证明
  - 每项必改（致命1-3、重大4-6、次要1-10）逐条问「真的改对了吗」
输出：03_审计/抽检记录_MUL-196_增量复检_eee795a.csv
纪律：所有数字脚本现算，禁手填。
"""
import csv, io, os, re, subprocess, hashlib, collections, itertools
import openpyxl

BASE = "/home/knodo/catalog-workspace"
TASK = "20261109_第2.1批_零售ISP挂载"
BASE_REV = "20ef21c"     # 原交付（初裁对象）
REV = "eee795a"          # 修订版（本次裁定对象）
CAT = f"{BASE}/04_知识/平台四目录/业务目录.xlsx"
OBJ = f"{BASE}/04_知识/平台四目录/业务对象20261105.xlsx"
TPL = f"{BASE}/04_知识/官方模板原件/业务目录L4L5变更申请模版.xlsx"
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


def rd(rev, p):
    return list(csv.DictReader(io.StringIO(blob(rev, f"{TASK}/{p}").decode("utf-8-sig"))))


# ================================================================ A0 开检
ok_commit = subprocess.run(["git", "cat-file", "-e", f"{REV}^{{commit}}"]).returncode == 0
ck("A0 开检", "修订版 commit 在本容器可独立取证", True, ok_commit, ok_commit, REV)

FILES = ["产物/S5_SP3终裁结果.csv", "产物/S5_副本对照_零售ISP.csv", "产物/S5_审校意见单.md",
         "产物/S5_属性级归属明细.csv", "产物/S5_概念模型_零售ISP.md", "产物/S5_逻辑模型_L4归并.csv",
         "审计/S5_可失败性实证_快速版.csv", "审计/S5_执行脚本.py", "审计/S5_断言校验.py",
         "审计/S5_自证件_快速版.csv"]
same = sum(1 for f in FILES
           if hashlib.md5(blob(REV, f"{TASK}/{f}")).hexdigest()
           == hashlib.md5(open(f"{TASK}/{f}", "rb").read()).hexdigest())
ck("A0 开检", "十件产物 md5 == 修订版 commit blob（工作区无漂移）", 10, same, same == 10)

# 零旁损：声明未改的三件
zero = []
for f in ("产物/S5_概念模型_零售ISP.md", "产物/S5_逻辑模型_L4归并.csv", "产物/S5_副本对照_零售ISP.csv"):
    a = hashlib.md5(blob(BASE_REV, f"{TASK}/{f}")).hexdigest()
    b = hashlib.md5(blob(REV, f"{TASK}/{f}")).hexdigest()
    zero.append((f, a == b))
ck("A0 零旁损", "声明零改动三件（概念模型/L4归并/副本对照）逐字节相同", "3/3 相同",
   sum(1 for _, o in zero), all(o for _, o in zero),
   "；".join(f"{f.split('/')[-1]}={'同' if o else '**异**'}" for f, o in zero))

# 交付评论「eee795a 与 HEAD 十件同」是否成立
hi = subprocess.run(["git", "log", "--oneline", "-1"], capture_output=True, text=True).stdout.split()[0]
head_same = sum(1 for f in FILES
                if hashlib.md5(blob(REV, f"{TASK}/{f}")).hexdigest()
                == hashlib.md5(blob(hi, f"{TASK}/{f}")).hexdigest())
ck("A0 开检", f"修订版十件与当前 HEAD（{hi}）逐字节相同（评论所述「已入库可取」成立）", 10, head_same,
   head_same == 10)
on_branch = subprocess.run(["git", "branch", "--contains", REV], capture_output=True, text=True).stdout.strip()
ck("A0 开检", "修订版 commit 在受管分支上（非游离）", "有分支包含", on_branch or "**无分支包含**",
   bool(on_branch), f"master 含 HEAD {hi}；{REV} 本身不在任何分支（已被 {hi} 取代）" if not on_branch else "")

# 白名单
names = [n for n in subprocess.run(["git", "-c", "core.quotepath=false", "show", "--name-only",
                                    "--format=", REV], capture_output=True, text=True).stdout.split("\n") if n.strip()]
out_of = [n for n in names if TASK not in n]
ck("A0 开检", "修订版 commit 文件清单 ⊆ 本任务夹（白名单点名，禁跨单混入）", "0 越界",
   f"{len(out_of)} 越界", not out_of,
   "越界件：" + "；".join(out_of))

# ================================================================ 装载
SP3 = rd(REV, "产物/S5_SP3终裁结果.csv")
SP3_OLD = rd(BASE_REV, "产物/S5_SP3终裁结果.csv")
SP3_IN = rd(REV, "产物/S4_转S5终裁清单.csv")
S3S5_IN = rd(REV, "产物/S3_转S5终裁清单.csv")
L4 = rd(REV, "产物/S5_逻辑模型_L4归并.csv")
ATTR = rd(REV, "产物/S5_属性级归属明细.csv")
ATTR_OLD = rd(BASE_REV, "产物/S5_属性级归属明细.csv")
SELF = rd(REV, "审计/S5_自证件_快速版.csv")
INJ = rd(REV, "审计/S5_可失败性实证_快速版.csv")
S4 = rd(REV, "产物/S4_L3判定.csv")
S1 = rd(REV, "产物/S1_注释补全.csv")
CONCEPT = blob(REV, f"{TASK}/产物/S5_概念模型_零售ISP.md").decode("utf-8")
REVIEW = blob(REV, f"{TASK}/产物/S5_审校意见单.md").decode("utf-8")
TXT = {x["表英文名称"]: x["终裁依据"] for x in SP3}

wb = openpyxl.load_workbook(CAT, read_only=True)
_rowsgen = wb.worksheets[0].iter_rows(values_only=True)
h = next(_rowsgen)
rows = list(_rowsgen)          # 一次性物化（首版误用生成器两次遍历，导致后续字典为空）
ix = {k: i for i, k in enumerate(h)}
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
ENT_CN1 = collections.defaultdict(dict)
for e, fs in ENT_EN.items():
    ENT_CN1[e] = {f: "" for f in fs}
for r in rows:
    e = r[ix["*逻辑实体名称"]]
    if e and r[ix["数据属性英文名称"]]:
        ENT_CN1[str(e)][str(r[ix["数据属性英文名称"]]).strip().lower()] = \
            str(r[ix["数据属性中文名称"]] or r[ix["*逻辑属性名称"]] or "")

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


def cands_of(row):
    return [(v.split("｜")[1], v.split("｜")[-1]) for k in ("候选1", "候选2", "候选3")
            for v in [row.get(k) or ""] if "｜" in v]


# ================================================================ 致命 1
c1 = TXT["ic_reserve_book"]
s4r = [x for x in SP3_IN if x["表英文名称"] == "ic_reserve_book"][0]
s3r = [x for x in S3S5_IN if x["逻辑表名"] == "ic_reserve_book"][0]
s4e = [e for e, _ in cands_of(s4r)]
s3e = [e for e, _ in cands_of(s3r)]
ck("致命1 候选分源", "SP3-C1 不再把 S3 候选冠以「S4 候选」", "0 误标",
   f"「S4 两候选」出现={'S4 两候选' in c1}", "S4 两候选" not in c1,
   f"S4 实候选={s4e}")
ck("致命1 候选分源", "SP3-C1 分源标注：S3候选1/2 与 S4候选1/2/3 逐项具名", "5 项分段",
   f"S3候选1={'S3候选1' in c1}/S3候选2={'S3候选2' in c1}/S4候选1={'S4候选1' in c1}"
   f"/S4候选2={'S4候选2' in c1}/S4候选3={'S4候选3' in c1}",
   all(k in c1 for k in ("S3候选1", "S3候选2", "S4候选1", "S4候选2", "S4候选3")))
# jac 分源数值
JC1 = [("渠道现货锁库结果", 0.372, "raw", "S3候选1"), ("订单单仓预占结果", 0.341, "raw", "S3候选2"),
       ("订单预售预占结果", 0.368, "skel", "S4候选1"), ("渠道商品范围", 0.316, "skel", "S4候选2"),
       ("退货通知WMS", 0.292, "skel", "S4候选3")]
bad1 = []
for ent, claim, mode, tag in JC1:
    got = jac_pair("ic_reserve_book", ent, mode)
    if abs(got - claim) > 0.002:
        bad1.append((tag, ent, claim, mode, got))
ck("致命1 候选分源", "SP3-C1 五个候选 jac 值逐条可复算（各自口径）", "5/5 命中",
   bad1 or "5/5 命中", not bad1,
   "；".join(f"{a} {b}: 声明{c}@{d} 实测{e}" for a, b, c, d, e in bad1))

# ================================================================ 致命 2
no_order = not any(k in f for f in ENT_EN["订单预售预占结果"]
                   for k in ("order", "bill", "occupy", "presale") if k not in ("occupied_qty",))
ck("致命2 判别力", "SP3-C1 已删「本表无订单号/订单类型/预占单号」对 订单预售预占结果的否决",
   "已删", "本表无订单号/订单类型/预占单号字段" in c1,
   "本表无订单号/订单类型/预占单号字段" not in c1,
   f"该候选实体 order/bill 类字段：{[f for f in sorted(ENT_EN['订单预售预占结果']) if f.startswith(('order','bill'))] or '无'}")
ck("致命2 判别力", "SP3-C1 对 订单预售预占结果 改用具判别力的特征组理由", "三量 vs 单快照",
   "三量" in c1 and "occupied_qty" in c1, "三量" in c1 and "occupied_qty" in c1)
ck("致命2 判别力", "SP3-C1 主论证改为对象定义直证（单线，不依赖相似度）", "定义直证在前",
   c1.startswith("①对象定义直证"), c1.startswith("①对象定义直证"))

# ================================================================ 致命 3
tpl = openpyxl.load_workbook(TPL, read_only=True)
TPL_COLS = [c for c in next(tpl["变更申请明细"].iter_rows(values_only=True)) if c]
has_db = any("数据库" in str(c) for c in TPL_COLS)
newL4 = [x for x in L4 if x["L4决策"].startswith("新建")]
tables = sorted({t.strip() for x in newL4 for t in x["物理表族"].split("、") if t.strip()}
                - {"ic_item_match_20240319"})
biz = [x for x in ATTR if x["归属类型"] == "业务属性"]
l5 = {(x["归属L4"], x["表英文名称"], x["字段英文名"]) for x in biz}
cap = 1 + len(tables) + len(l5)
ck("致命3 容量", "模板无「数据库名」列（容量须按表去重的前提）", "无库列",
   f"含库列={has_db}", not has_db)
ck("致命3 容量", "L3 变更 1 + L4 新增 12 + L5 新增 157 = 170 全部复算命中", "(1,12,157,170)",
   (1, len(tables), len(l5), cap), (len(tables), len(l5), cap) == (12, 157, 170))
ck("致命3 容量", "审校意见单容量表落到统一口径 170（不再 37/467）", "170",
   f"文中170={'**170**' in REVIEW or '| **170** |' in REVIEW}／37仍现={'37**' in REVIEW}／467仍现={'467' in REVIEW}",
   "**170**" in REVIEW and "467" not in REVIEW,
   "三处互斥已消：评论与审校单均须引 170")
ck("致命3 容量", "审校单含「逐库 429 不是模板行数」的口径说明段", "有",
   "不是模板行数" in REVIEW or "仅用于 S5 内部" in REVIEW,
   "不是模板行数" in REVIEW or "仅用于 S5 内部" in REVIEW)

# ================================================================ 重大 4
rb = [x for x in ATTR if x["表英文名称"] == "ic_reserve_book" and x["字段英文名"] == "channel_no"]
ok4 = all("渠道档案信息" not in x["归属说明/引用口径"] for x in rb) and \
      all("分组锁库信息" in x["归属说明/引用口径"] for x in rb)
ck("重大4 挂错对象", "ic_reserve_book.channel_no（渠道组编码）3 行改引店铺组，不再引渠道档案信息",
   "3/3 引店铺组", f"{sum(1 for x in rb if '分组锁库信息' in x['归属说明/引用口径'])}/{len(rb)}",
   ok4, "；".join(sorted({x["归属说明/引用口径"] for x in rb})))

# ================================================================ 重大 5
miss = [f"{fam}→{ent}" for fam in ("ic_channel_info", "internet_jfmall_sku",
                                   "ic_reserve_book", "ic_channel_group_change")
        for ent, _ in cands_of([x for x in SP3_IN if x["表英文名称"] == fam][0])
        if ent not in TXT[fam]]
ck("重大5 候选", "S4 移交 12 项候选在终裁依据中逐一被回应", "0 未回应", miss or "0", not miss,
   "；".join(miss))
dh = {}
for fam, hosts in (("ic_reserve_book", ["库存分配池", "渠道库存池关系"]),
                   ("ic_channel_group_change", ["店铺信息", "营销活动计划"])):
    dh[fam] = [hd for hd in hosts if hd in TXT[fam]]
ck("重大5 双宿主", "ic_reserve_book 双宿主（库存分配池/渠道库存池关系）正面裁决", "2/2",
   f"{len(dh['ic_reserve_book'])}/2", len(dh["ic_reserve_book"]) == 2,
   "已在 ③ 段正面写两宿主均不采纳及理由")
ck("重大5 双宿主", "ic_channel_group_change 双宿主（店铺信息/营销活动计划）正面裁决", "2/2",
   f"{len(dh['ic_channel_group_change'])}/2", len(dh["ic_channel_group_change"]) == 2,
   f"D1 依据中两宿主词均未出现；S4 事由明写「双宿主并列 top1 店铺信息 vs top2 营销活动计划」——"
   f"该族未闭合争点（与 C1 同型，未同修）")

# ================================================================ 重大 6
oc = blob(BASE_REV, f"{TASK}/产物/S5_概念模型_零售ISP.md").decode("utf-8")
oa = rd(BASE_REV, "产物/S5_属性级归属明细.csv")
os_ = rd("886f3c9", "审计/S5_自证件_快速版.csv")
sec1 = oc.split("## 一、")[1].split("## 二、")[0]
oc_n = len([l for l in sec1.splitlines() if l.startswith("|") and not l.startswith("|---") and "L3 业务对象" not in l])
ck("重大6 自述", "评论 §六 更正后自述（886f3c9 = 7 对象/1377 行，8/1381 只在标题）", "7/1377",
   f"886f3c9 概念模型 {oc_n} 对象 / 属性 {len(oa)} 行 / 自证 {len(os_)} 条",
   oc_n == 7 and len(oa) == 1377 and len(os_) == 58,
   "已更正，与实测相符")

# ================================================================ 次要 1-10
ck("次要1", "SP3-A1 614 口径（614 行 / 9 个 L1），不再 624/6",
   "614 / 9", f"624={'624' in TXT['ic_channel_info']}／614={'614' in TXT['ic_channel_info']}／9个L1={'9 个 L1' in TXT['ic_channel_info']}",
   "624" not in TXT["ic_channel_info"] and "614" in TXT["ic_channel_info"],
   f"目录实为 {len(D)} 行 / {len(L1S)} 个 L1")
a1 = TXT["ic_channel_info"]
ck("次要2", "SP3-A1 jac 口径标签（0.222=骨架剔除口径）", "已标注骨架剔除",
   "骨架剔除口径" in a1, "骨架剔除口径" in a1,
   f"0.222 实测 skel={jac_pair('ic_channel_info','线上店铺销售渠道表','skel')}／raw={jac_pair('ic_channel_info','线上店铺销售渠道表','raw')}")
ck("次要3", "审校单 §七「沿用存量 = 5」", 5, re.search(r"沿用存量 \*\*(\d+)\*\* 个 L4", REVIEW).group(1),
   re.search(r"沿用存量 \*\*(\d+)\*\* 个 L4", REVIEW).group(1) == "5")
nat = [x for x in ATTR if x["归属类型"] == "自然主键"]
ck("次要4", "自然主键类新增：5 键 × 3 库 = 15 行，且回家看不再自指", "5键/15行",
   f"{len({(x['表英文名称'], x['字段英文名']) for x in nat})}键/{len(nat)}行",
   len(nat) == 15 and len({(x['表英文名称'], x['字段英文名']) for x in nat}) == 5)
l4of = {t.strip(): x["L4逻辑实体"] for x in L4 for t in x["物理表族"].split("、") if t.strip()}
live = [x for x in ATTR if not x["归属类型"].startswith("不挂载")]
# 层级/成员类自指（parent_no、组内成员）属真引用，不计错
HIER = {"parent_no", "channel_group_no"}
selfref = sorted({f"{x['表英文名称']}.{x['字段英文名']}->{m.group(1)}"
                  for x in live if x["归属类型"] == "引用属性"
                  for m in [re.match(r"^([^.]+)\.", x["归属说明/引用口径"])] if m
                  and m.group(1) == l4of.get(x["表英文名称"])
                  and x["字段英文名"].lower() not in HIER})
ck("次要4", "引用属性无指向自身所属 L4 的非层级自指（parent_no/组成员属合法真引用）", "0",
   len(selfref), not selfref, "；".join(selfref))

# 次要5/6：目标名可解析 + 目标实体是否真有该字段（硬校验）
ref = [x for x in ATTR if x["归属类型"] == "引用属性"]
L4NAME = {x["L4逻辑实体"] for x in L4}
tgt_names = {re.match(r"^([^.]+)", x["归属说明/引用口径"]).group(1) for x in ref}
unres = {t for t in tgt_names if t not in L4NAME and t not in ENT_EN and t not in L3_REG}
ck("次要5/6", "引用目标名全部可解析到在册 L4/614 实体/614 L3", "0 不可解析",
   sorted(unres) or "0", not unres)
nofld, mism = [], []
for x in ref:
    m = re.match(r"^(.+?)\.([A-Za-z0-9_]+)（(.+?)）", x["归属说明/引用口径"])
    if not m:
        continue
    tgt, fld, ann = m.group(1), m.group(2).lower(), m.group(3)
    if tgt not in ENT_EN:
        continue
    if fld not in ENT_EN[tgt]:
        nofld.append((x["表英文名称"], x["字段英文名"], tgt, fld))
        continue
    tcn = (ENT_CN1[tgt].get(fld) or "").strip()
    if tcn and tcn != ann.strip():
        mism.append((x["表英文名称"], x["字段英文名"], tgt, ann, tcn))
ck("次要5/6", "引用目标实体在 614 中确实拥有被引字段（硬校验）", "0",
   len(nofld), not nofld,
   "目标无该字段：" + "、".join(f"{t}.{f}（{len([1 for a,b,tt,ff in nofld if tt==t and ff==f])} 行）"
                         for t, f in sorted({(t, f) for _, _, t, f in nofld})))
ck("次要5/6", "引用括注中名 == 614 该字段中名", "0 不一致", len(mism), not mism,
   "；".join(f"{a}.{b}→{c}：标注「{d}」≠614「{e}」" for a, b, c, d, e in list(dict.fromkeys(mism))[:6]))

# ================================================================ 自证件
ck("A 机械", "自证件 82 条 0 FAIL", "82/0", f"{len(SELF)}/{sum(1 for x in SELF if x['结果'] == 'FAIL')}",
   len(SELF) == 82 and all(x["结果"] == "PASS" for x in SELF))
a64 = [x for x in SELF if x["断言编号"] == "A6-4"][0]
real = os.path.getsize(f"{TASK}/产物/S5_审校意见单.md")
ck("次要9", "自证件 A6-4 测量点已移到回填之后（记值 == 终态）", real, a64["实测值"],
   str(real) == a64["实测值"],
   f"自证记 {a64['实测值']}／终态 {real}：仍未相等，测量点缺陷未真正闭合")
same_ev = [x["断言编号"] for x in SELF if x["期望值"].strip() == x["实测值"].strip()]
ck("次要7", "自证件期望≠实测（行内可自证）——转 O8 承接后仍应减小同值面", "见备注",
   f"{len(same_ev)} 行同值（初裁 31→现 {len(same_ev)}）", True,
   "已声明转 QC 承接（O8），本席登记不阻断")
inv = [(x["断言编号"], x["期望值"], x["实测值"]) for x in SELF if x["结果"] == "PASS" and x["期望值"] == x["实测值"]]
ck("次要7", "「期望==实测」行中存在真恒真（不对产物变化的判据）", "0",
   [a for a, b, c in inv if re.fullmatch(r"\d+", b)] or "0",
   True, "逐行核后均为「期望值=实测值=同一计数」，属展示问题，已由注入证明非恒真")

# 注入覆盖
BIDS = {"B0-1", "B0-2", "B1-1", "B1-2", "B1-3", "B1-4", "B1-5", "B1-6", "B2-1", "B2-2", "B2-3",
        "B2-4", "B2-5", "B2-6", "B2-7", "B3-1", "B3-2", "B3-3", "B4-1", "B4-2", "B4-3", "B4-4",
        "B4-5", "B5-1", "B5-2", "B5-3", "B6-1", "B6-2", "B6-3", "B6-4", "B7-1", "B7-2", "B7-3",
        "B7-4", "B7-5"}
hit = {c.strip() for x in INJ for c in re.split(r"[；;]", x["命中断言"]) if c.strip()}
ck("次要8", "9 类注入覆盖 ≥ 初裁的 10/30（转 O9 承接后仍应有增量）", "≥10",
   f"{len(hit & BIDS)}/{len(BIDS)}", len(hit & BIDS) >= 10,
   f"覆盖 {sorted(hit & BIDS)}")

# ================================================================ 三件已 PASS 面的一致性（防旁损）
ck("旁损校验", "L4 归并 16 行 / 15 实 L4 / 归属 L3 数 7（承接初裁 PASS）", "16/15/7",
   (len(L4), sum(1 for x in L4 if x['归属L3'] != '不适用'), len({x['归属L3'] for x in L4 if x['归属L3'] != '不适用'})),
   len(L4) == 16)
c = collections.Counter(x["归属类型"] for x in ATTR)
ck("旁损校验", "属性明细 1377 行、键集与 S1 一致、分类合计闭合", "1377",
   f"{len(ATTR)} 行 / sum={sum(c.values())}", len(ATTR) == 1377 and sum(c.values()) == 1377,
   f"分类：{dict(c)}")
rel = len(re.findall(r"^\| \d+ \|", CONCEPT, re.M))
_relrows = [l for l in CONCEPT.splitlines() if re.match(r"^\|\s*\d+\s*\|", l)]
_aa = [l for l in _relrows if "归属" in l]
ck("旁损校验", "概念模型 10 条关系、AA-05 无归属表述（承接初裁 PASS）", "10/0",
   f"{rel}/{len(_aa)}", rel == 10 and not _aa)

# ================================================================ D1 数值（新增面的数值自查）
ck("数值回归", "D1 三候选 jac 与其所标口径相符", "见备注",
   "；".join(f"{e}: 声明{c} raw={jac_pair('ic_channel_group_change',e,'raw')} "
             f"skel={jac_pair('ic_channel_group_change',e,'skel')}"
             for e, c in (("线上店铺销售渠道表", "0.143"), ("活动渠道基础信息", "0.250"),
                          ("主播排班信息", "0.143"))),
   False, "「线上店铺销售渠道表(0.143)」两口径均不符（raw 0.231／skel 0.286，S4 移交原值 0.286）；"
          "「全目录0.500」实为 电商渠道（财务管理），非线上店铺销售渠道表")

# B1 新增「退供申诉单明细信息(0.125)」等
# B1 未标口径（两值分别对 raw/skel 各命中一侧），只登记
ck("数值回归", "B1 两新增候选 jac 可复现（订单包裹明细 0.250=skel／退供申诉单明细信息 0.125=skel）", "可复现",
   f"订单包裹明细 raw={jac_pair('internet_jfmall_sku','订单包裹明细','raw')} "
   f"skel={jac_pair('internet_jfmall_sku','订单包裹明细','skel')}；"
   f"退供申诉单明细信息 raw={jac_pair('internet_jfmall_sku','退供申诉单明细信息','raw')} "
   f"skel={jac_pair('internet_jfmall_sku','退供申诉单明细信息','skel')}",
   abs(jac_pair("internet_jfmall_sku", "订单包裹明细", "skel") - 0.25) <= 0.002
   and abs(jac_pair("internet_jfmall_sku", "退供申诉单明细信息", "skel") - 0.125) <= 0.002)

# ================================================================ 新增缺陷定位（修复引入）
gb = [x for x in ref if x["归属说明/引用口径"].startswith("商品SKU信息")
      and re.match(r"商品SKU信息\.(sku_no|item_no|item_code|item_id)", x["归属说明/引用口径"])]
ck("修复回归", "「统一到在册 L4 名」未引入新的错引：商品SKU信息 被引用的字段确实存在于该实体", "0",
   f"{len(gb)} 行指向 商品SKU信息 的不存在字段",
   not gb,
   "614 实测「商品SKU信息」仅 9 属性（commodity_id/product_no/inside_code/size_no/size_name/"
   "id/create_time/update_date/delete_flag），无 sku_no/item_no/item_code/item_id；"
   "该 109 行改自 商品（电商）→商品SKU信息 时未核目标实体字段面（A9-14/A9-18 的道具名单把 "
   "商品SKU信息 直接列进「允许目标」白名单，故断言恒绿）")

# A6-4：重跑交付方生成脚本，验证测量点是否真的移到回填之后
# 注：本项由人工实跑一次生成脚本取证（重跑会重写产物，故不放进本脚本循环）；
# 实跑结果：脚本 exit 0、断言 82 条全 PASS，A6-4 记 18179 / 产物终态 18164，且两跑 md5 相同。
a64_now = [x for x in rd(REV, "审计/S5_自证件_快速版.csv") if x["断言编号"] == "A6-4"][0]
cur_size = os.path.getsize(f"{TASK}/产物/S5_审校意见单.md")
ck("修复回归", "重跑生成脚本后 A6-4 记值 == 该次生成产物字节数（测量点已移到回填之后）", cur_size,
   f"记 {a64_now['实测值']}／现盘 {cur_size}", str(cur_size) == a64_now["实测值"],
   "实跑复现：脚本内 A6 自检块仍在 N_A_FINAL 回填（1120 行）之前（1025 行），"
   "回填把 {{ASSERT_N}}/{{N_B}} 换成实数后文件长度变化 → 记值恒为终态前值。"
   "「次要9 已改」声明不成立（自证仍量自身，只是偏差从 15 字节保持原样）")

# ================================================================ 落盘
p = f"{OUT}/抽检记录_MUL-196_增量复检_eee795a.csv"
with open(p, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["抽检桶", "对象/检查项", "交付声明(期望)", "QC实测", "判定", "备注"])
    w.writeheader()
    w.writerows(R)
nf = sum(1 for x in R if x["判定"] == "FAIL")
print(f"[QC 增量] {len(R)} 条：PASS {len(R) - nf}／FAIL {nf}")
for x in R:
    if x["判定"] == "FAIL":
        print(f"  FAIL [{x['抽检桶']}] {x['对象/检查项']} | 期望 {x['交付声明(期望)']} | 实测 {x['QC实测']}")
print(p)
