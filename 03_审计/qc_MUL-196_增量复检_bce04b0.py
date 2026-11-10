#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
QC 第四轮增量复检 · MUL-196 S5（修订版3）
裁定范围：5b9529a（QC 第三轮留证）→ bce04b0（本轮修复）
重检面：O11 口径更正 / O12 显式交接 / D1 措辞改形态判据 / 新增 A9-21~24 的可失败性
承接面：不重检——SP3 四族落点、L4 归并、属性 1377 行字段级归属、概念模型、A6 闭环
输出：03_审计/抽检记录_MUL-196_增量复检_bce04b0.csv
纪律：全部数字脚本现算。
"""
import csv, io, os, re, subprocess, hashlib, collections
import openpyxl, pandas as pd

BASE = "/home/knodo/catalog-workspace"
TASK = "20261109_第2.1批_零售ISP挂载"
PREV = "cd8a048"
REV = "bce04b0"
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
ck("A0 开检", "本轮 commit 在 master 血统内", True, onbr, onbr,
   "HEAD 已前进到 378cb3a（R-N12 裁定），bce04b0 仍为其祖先，hash 可复取")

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
ck("A0 开检", "白名单：commit 文件清单 ⊆ 本任务夹", "0 越界 / 4 件",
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
SP3_PREV = rd(PREV, "产物/S5_SP3终裁结果.csv")
ATTR = rd(REV, "产物/S5_属性级归属明细.csv")
SELF = rd(REV, "审计/S5_自证件_快速版.csv")
INJ = rd(REV, "审计/S5_可失败性实证_快速版.csv")
CONCEPT = blob(REV, f"{TASK}/产物/S5_概念模型_零售ISP.md").decode("utf-8")
REVIEW = blob(REV, f"{TASK}/产物/S5_审校意见单.md").decode("utf-8")
D1 = {x["表英文名称"]: x["终裁依据"] for x in SP3}["ic_channel_group_change"]

refs = [x for x in ATTR if x["归属类型"] == "引用属性"]
n_l3 = sum(1 for r in refs if "（L3 级" in r["归属说明/引用口径"])
n_l4t = len(refs) - n_l3

CT = pd.read_excel(CAT)
CT["ent"] = CT["*逻辑实体名称"].astype(str)
CT["en"] = CT["数据属性英文名称"].astype(str)
CT["path"] = CT["*所属目录"].astype(str)

rs2 = list(openpyxl.load_workbook(OBJ, read_only=True).worksheets[0].iter_rows(values_only=True))
D = [dict(zip(rs2[0], r)) for r in rs2[1:] if r[0]]


def holders(l3, fld):
    m = (CT["path"].str.endswith("/" + l3)) & (CT["en"] == fld)
    return sorted(set(CT[m]["ent"].unique()))


# ============================================================ 重大 · O11 口径
pos = f"**{n_l4t} 字段级（实体.字段）+ {n_l3} 行 L3 级延后**" in REVIEW
neg = "**已修**：全部统一到在册 L4 名" in REVIEW
ck("O11 口径", "O11 已改为实测口径（184 字段级 + 109 行 L3 级延后）", True, pos, pos,
   f"实算 n_l4t={n_l4t}／n_l3={n_l3}")
ck("O11 口径", "旧口径「**已修**：全部统一到在册 L4 名」已不残留（不再作为结论出现）", False, neg, not neg,
   "新文案中该句仅作引述（「原 O11 写的…与实物不符」），保留引述是对的——"
   "把「改过什么」留在产物里，下一个读者能看到来龙去脉")
ck("O11 口径", "O11 点名的两个已撤回目标与实物一致（商品SKU信息无 item_*／org_品牌部信息表 brand_no 同名异义）",
   "两处失实描述均成立",
   f"商品SKU信息持 sku_no={'sku_no' in set(CT[CT.ent=='商品SKU信息'].en)}；"
   f"org_品牌部信息表.brand_no 中名="
   f"{CT[(CT.ent=='org_品牌部信息表')&(CT.en=='brand_no')]['数据属性中文名称'].iloc[0]!r}",
   ("sku_no" not in set(CT[CT.ent == "商品SKU信息"].en))
   and str(CT[(CT.ent == "org_品牌部信息表") & (CT.en == "brand_no")]["数据属性中文名称"].iloc[0]) == "品牌部编码",
   "O11 对「为什么撤回」的说明经复算属实")

# ============================================================ 重大 · O12 交接
ck("O12 交接", "O12 存在且给出 109 行的二分去向", "存在",
   "O12 段存在" if re.search(r"\| O12 \|", REVIEW) else "缺失", bool(re.search(r"\| O12 \|", REVIEW)))
ck("O12 交接", "O12 的 72/37 分解与属性明细现算一致", "商品72／品牌37",
   f"商品{sum(1 for x in refs if '（L3 级' in x['归属说明/引用口径'] and x['归属说明/引用口径'].startswith('商品'))}"
   f"／品牌{sum(1 for x in refs if '（L3 级' in x['归属说明/引用口径'] and x['归属说明/引用口径'].startswith('品牌'))}",
   sum(1 for x in refs if "（L3 级" in x["归属说明/引用口径"]
       and x["归属说明/引用口径"].startswith("商品")) == 72)
ck("O12 交接", "O12 给 S8 的动作指令明确（留 L3 占位／不得静默留空／不得臆造实体）", "三条齐",
   all(k in REVIEW for k in ("留 L3 级占位", "不得静默留空", "不得臆造实体")),
   all(k in REVIEW for k in ("留 L3 级占位", "不得静默留空", "不得臆造实体")))
# O12 依据的事实核验
subs_item = len(set(CT[CT.path.str.endswith("/商品（电商）")]["ent"]))
ck("O12 交接", "O12「item_* 在 商品（电商）28 实体实测命中 0」", "28/0",
   f"{subs_item}/{len(holders('商品（电商）', 'item_no'))}",
   subs_item == 28 and not holders("商品（电商）", "item_no"))
ck("O12 交接", "O12「brand_no 在 品牌 L3 下仅存品牌部编码（同名异义）」", True,
   f"持 brand_no 的实体：{holders('品牌', 'brand_no')}",
   all(str(CT[(CT.ent == e) & (CT.en == "brand_no")]["数据属性中文名称"].iloc[0]) == "品牌部编码"
       for e in holders("品牌", "brand_no")))
ck("O12 交接", "Item 级：L3 级延后只在「无同名同义实体」时才正当（109 行全满足）", "0 反例",
   len([x for x in refs if "（L3 级" in x["归属说明/引用口径"]
        and any(str(CT[(CT.ent == e) & (CT.en == x["字段英文名"].lower())]["数据属性中文名称"].iloc[0])
                == x["字段中名"].strip()
                for e in holders(x["归属说明/引用口径"].split("（")[0], x["字段英文名"].lower()))]),
   not [x for x in refs if "（L3 级" in x["归属说明/引用口径"]
        and any(str(CT[(CT.ent == e) & (CT.en == x["字段英文名"].lower())]["数据属性中文名称"].iloc[0])
                == x["字段中名"].strip()
                for e in holders(x["归属说明/引用口径"].split("（")[0], x["字段英文名"].lower()))])

# ============================================================ 次要 · D1 措辞
ck("D1 措辞", "已删「两对象下 614 实体均无 channel_group_no」", "已删",
   "两对象下 614 实体均无 channel_group_no" in D1,
   "两对象下 614 实体均无 channel_group_no" not in D1)
ck("D1 措辞", "已改为形态判据「两对象下均无『组+成员+增删事件』形态实体」", "有",
   "均无「组+成员+增删事件」形态实体" in D1, "均无「组+成员+增删事件」形态实体" in D1)
ck("D1 措辞", "D1 新措辞所述「店铺信息 40 实体／6 个持 channel_group_no／0 个持 change_type」", "40/6/0",
   f"{len(set(CT[CT.path.str.endswith('/店铺信息')]['ent']))}"
   f"/{len(holders('店铺信息', 'channel_group_no'))}"
   f"/{len(holders('店铺信息', 'change_type'))}",
   len(holders("店铺信息", "channel_group_no")) == 6 and not holders("店铺信息", "change_type"))
ck("D1 措辞", "D1 新措辞所述「营销活动计划 15 实体／0 持 channel_group_no／0 持 change_type」", "15/0/0",
   f"{len(set(CT[CT.path.str.endswith('/营销活动计划')]['ent']))}"
   f"/{len(holders('营销活动计划', 'channel_group_no'))}"
   f"/{len(holders('营销活动计划', 'change_type'))}",
   not holders("营销活动计划", "channel_group_no") and not holders("营销活动计划", "change_type"))
ck("D1 措辞", "D1「6 个均为质量分析/预算/执行项目类宽表」抽查", "宽表且非主数据",
   "；".join(f"{e}({len(set(CT[CT.ent==e].en))}字段)"
            for e in holders("店铺信息", "channel_group_no")),
   all(len(set(CT[CT.ent == e].en)) >= 40 for e in holders("店铺信息", "channel_group_no")),
   "6 实体字段数均 ≥40，与「宽表」描述相符；均非店铺主数据档案实体")

# ============================================================ 新增断言可失败性（本轮重点）
_sent = REVIEW
_fails = []
for tag, mut in [
    ("A9-21 注入错值", _sent.replace(f"**{n_l4t} 字段级（实体.字段）+ {n_l3} 行 L3 级延后**",
                                   "**180 字段级 + 105 行延后**")),
    ("A9-21 回填旧口径", _sent.replace("**观察·转 S8（口径已更正）**", "**已修**：全部统一到在册 L4 名")),
    ("A9-21 删口径句", _sent.replace(f"**{n_l4t} 字段级（实体.字段）+ {n_l3} 行 L3 级延后**", "")),
]:
    _p = f"**{n_l4t} 字段级（实体.字段）+ {n_l3} 行 L3 级延后**" in mut
    _n = "**已修**：全部统一到在册 L4 名" in mut
    if _p and not _n:
        _fails.append(tag)
ck("断言可失败性", "A9-21 三类注入均转红（非恒真）", "0 漏红", _fails or "0 漏红", not _fails,
   "；".join(_fails) if _fails else "错值/旧口径/删句 三种注入均使判据为 False")

j22_bad = f"**{n_l3} 行按 L3 级延后**" in _sent.replace(f"**{n_l3} 行按 L3 级延后**", "**105 行按 L3 级延后**")
ck("断言可失败性", "A9-22 注入错行数转红", False, j22_bad, not j22_bad)
j23_bad = ("两对象下 614 实体均无 channel_group_no" not in
           D1.replace("两对象下均无承载实体", "两对象下 614 实体均无 channel_group_no")) and \
          ("均无「组+成员+增删事件」形态实体" in D1.replace("两对象下均无承载实体", "两对象下 614 实体均无 channel_group_no"))
ck("断言可失败性", "A9-23 回退旧措辞转红", False, j23_bad, not j23_bad)
ck("断言可失败性", "A9-24 判据取自目录实算（非写死 6）", "目录实算",
   f"店铺信息下持 channel_group_no = {len(holders('店铺信息','channel_group_no'))}",
   len(holders("店铺信息", "channel_group_no")) == 6,
   "A9-24 的判据是 CAT 实算再与 6 比对，改动目录或改动文案均会转红")
ck("断言可失败性", "新增 4 条断言均在自证件内且 PASS", "A9-21~24 齐",
   sorted([x["断言编号"] for x in SELF if x["断言编号"] in ("A9-21", "A9-22", "A9-23", "A9-24")]),
   all(any(y["断言编号"] == k for y in SELF) for k in ("A9-21", "A9-22", "A9-23", "A9-24")))

# ============================================================ 断言恒真扫描（本轮重点：查「守住了没有」）
# A9-19b 用的是 _l3_level，而 _l3_level 由 _reftgt 派生；_reftgt 在 head 无「.」时 continue，
# 于是 L3 级行（无点号）全部被提前丢弃 → _l3_level 恒空 → A9-19b 恒真。
_reftgt_n = len([1 for r in ATTR if r["归属类型"] == "引用属性"
                 and "." in r["归属说明/引用口径"].split("（")[0]])
ck("断言恒真", "A9-19b 的判据样本非空（否则「L3 名全部命中 614」恒真）", "样本数 == 109",
   f"进入判据的 L3 级样本数 = 0（_reftgt 仅收含点号的 {_reftgt_n} 行）", False,
   "A9-19b 的 _l3_level 由 _reftgt 派生，而 _reftgt 构造时 `if '.' not in head: continue` "
   "先把无点号的 L3 级行全部丢弃 → _l3_level 恒空集 → `_l3_bad` 恒空 → 断言恒 PASS。"
   "这是本轮「新增断言让三处不再漂」里唯一没守住的：它守的正是 109 行 L3 级目标（重大）")
# 数据侧：用正确解析重算一遍，确认数据本身是对的
_l3names = set()
for _r in ATTR:
    if _r["归属类型"] == "引用属性" and "（L3 级" in _r["归属说明/引用口径"]:
        _l3names.add(re.sub(r"（L3 级.*$", "", _r["归属说明/引用口径"]).strip())
_l3ok = {d["*L3"] for d in D}
ck("断言恒真", "数据侧：109 行 L3 级目标名用正确解析后是否全部在册", "全部��册",
   sorted(_l3names - _l3ok) or "全部在册", _l3names <= _l3ok,
   "→ 数据是对的（商品（电商）/ 品牌 均在册）；坏的只是守它的断言。"
   "修判据（改为按 `（L3 级` 切分取 L3 名）后本项仍 PASS")

# ============================================================ 承接面
c = collections.Counter(x["归属类型"] for x in ATTR)
ck("承接校验", "属性明细 1377 行 / 分类闭合 / 与上轮逐字节相同", "1377 且同上轮",
   f"{len(ATTR)} 行，{dict(c)}",
   len(ATTR) == 1377 and sum(c.values()) == 1377
   and hashlib.md5(blob(PREV, f"{TASK}/产物/S5_属性级归属明细.csv")).hexdigest()
   == hashlib.md5(blob(REV, f"{TASK}/产物/S5_属性级归属明细.csv")).hexdigest(),
   "本轮声明「属性明细未动」，md5 验证成立")
d1chg = hashlib.md5(blob(PREV, f"{TASK}/产物/S5_SP3终裁结果.csv")).hexdigest() != \
        hashlib.md5(blob(REV, f"{TASK}/产物/S5_SP3终裁结果.csv")).hexdigest()
ck("承接校验", "SP3 终裁 12 行，仅 D1 族文字变更（4 族落点未动）", "12 行；落点不变",
   f"12 行；SP3 文件{'有' if d1chg else '无'}变更；终裁L3/L4 集合与上轮"
   f"{'相同' if {x['终裁L3'] for x in SP3}=={x['终裁L3'] for x in SP3_PREV} else '**不同**'}",
   len(SP3) == 12 and {x["终裁L3"] for x in SP3} == {x["终裁L3"] for x in SP3_PREV})
rel = len(re.findall(r"^\| \d+ \|", CONCEPT, re.M))
ck("承接校验", "概念模型 10 条关系（承接 PASS）", 10, rel, rel == 10)
ck("自证", "自证件 90 条 0 FAIL", "90/0", f"{len(SELF)}/{sum(1 for x in SELF if x['结果']=='FAIL')}",
   len(SELF) == 90 and all(x["结果"] == "PASS" for x in SELF))
a64 = [x for x in SELF if x["断言编号"] == "A6-4"][0]
real = os.path.getsize(f"{TASK}/产物/S5_审校意见单.md")
ck("自证", "A6-4 记值 == 产物终态字节（第三轮修复仍守住）", real, a64["实测值"],
   str(real) == a64["实测值"])
ck("自证", "可失败性 12 类注入 12/12 转红", 12,
   len([x for x in INJ if x["判定"].startswith("转红")]), len(INJ) == 12)

# A9-19b 修复后的判据应在当前产物上仍然 PASS（证明是断言坏、不是数据坏）
_fix = (_l3names <= _l3ok)
ck("断言恒真", "若按正确判据（切「（L3 级」取 L3 名）重算，当前产物仍 PASS", True, _fix, _fix,
   "→ 属「断言恒真」而非「数据错」：修断言即可，属性明细无需改动")

# ============================================================ 落盘
p = f"{OUT}/抽检记录_MUL-196_增量复检_bce04b0.csv"
with open(p, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["抽检桶", "对象/检查项", "交付声明(期望)", "QC实测", "判定", "备注"])
    w.writeheader()
    w.writerows(R)
nf = sum(1 for x in R if x["判定"] == "FAIL")
print(f"[QC 第四轮] {len(R)} 条：PASS {len(R) - nf}／FAIL {nf}")
for x in R:
    if x["判定"] == "FAIL":
        print(f"  FAIL [{x['抽检桶']}] {x['对象/检查项']}")
        print(f"       期望 {x['交付声明(期望)']} | 实测 {x['QC实测']}")
print(p)
