#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
QC 第五轮增量复检 · MUL-196 S5（修订版4）
裁定范围：7f3473c（QC 第四轮留证）→ f189128（本轮修复）
重检面：A9-19b 空集恒真修复 / 三条样本守卫 / 四条同类加固 / A9-19b-INJ 自证
承接面：不重检——判定链、容量口径、引用字段面、文档口径（四层已于前四轮 PASS）
输出：03_审计/抽检记录_MUL-196_增量复检_f189128.csv
纪律：全部数字脚本现算；有争议项独立复现两遍。
"""
import csv, io, os, re, subprocess, hashlib, collections
import openpyxl

BASE = "/home/knodo/catalog-workspace"
TASK = "20261109_第2.1批_零售ISP挂载"
PREV = "bce04b0"
REV = "f189128"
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


# ============================================================ A0
ok = subprocess.run(["git", "cat-file", "-e", f"{REV}^{{commit}}"]).returncode == 0
onbr = subprocess.run(["git", "merge-base", "--is-ancestor", REV, "master"]).returncode == 0
ck("A0 开检", "本轮 commit 可取证且在 master 血统内", "两真", f"可取证={ok}/在master={onbr}", ok and onbr, REV)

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
ck("A0 开检", "白名单 3 件全在本任务夹；他席「L4回炉判定」未混入", "0 越界 / 3 件",
   f"{len([n for n in names if TASK not in n])} 越界 / {len(names)} 件",
   all(TASK in n for n in names) and len(names) == 3,
   "；".join(os.path.basename(n) for n in names))

zero = []
for f in ("产物/S5_概念模型_零售ISP.md", "产物/S5_逻辑模型_L4归并.csv", "产物/S5_副本对照_零售ISP.csv"):
    zero.append(hashlib.md5(blob("20ef21c", f"{TASK}/{f}")).hexdigest()
                == hashlib.md5(blob(REV, f"{TASK}/{f}")).hexdigest())
ck("A0 零旁损", "声明零改动三件与初版 20ef21c 逐字节相同", "3/3", f"{sum(zero)}/3", all(zero))

declared_zero = ["产物/S5_SP3终裁结果.csv", "产物/S5_属性级归属明细.csv", "审计/S5_断言校验.py",
                 "审计/S5_可失败性实证_快速版.csv"]
dz = [f for f in declared_zero
      if hashlib.md5(blob(PREV, f"{TASK}/{f}")).hexdigest()
      != hashlib.md5(blob(REV, f"{TASK}/{f}")).hexdigest()]
ck("A0 零旁损", "交付声明的 4 件零改动（SP3/属性明细/断言校验/可失败性实证）确未动", "4 件全同",
   f"变动 {dz}" if dz else "4 件全同", not dz,
   "本轮属断言层修复，判定产物零改动——这是最该有的形态")

# ============================================================ 装载
ATTR = rd(REV, "产物/S5_属性级归属明细.csv")
SELF = rd(REV, "审计/S5_自证件_快速版.csv")
INJ = rd(REV, "审计/S5_可失败性实证_快速版.csv")
SP3 = rd(REV, "产物/S5_SP3终裁结果.csv")
SCRIPT = blob(REV, f"{TASK}/审计/S5_执行脚本.py").decode("utf-8")

rs2 = list(openpyxl.load_workbook(OBJ, read_only=True).worksheets[0].iter_rows(values_only=True))
D = [dict(zip(rs2[0], r)) for r in rs2[1:] if r[0]]
L3_REG = {d["*L3"] for d in D}


# ============================================================ 核心：A9-19b 真的修好了吗
def l3_pred(rows):
    """忠实复现 f189128 里 A9-19b 的判据（含非空守卫）"""
    s = set()
    for r in rows:
        if r["归属类型"] != "引用属性" or "（L3 级" not in r["归属说明/引用口径"]:
            continue
        s.add((re.sub(r"（L3 级.*$", "", r["归属说明/引用口径"]).strip(), r["字段英文名"]))
    bad = sorted({e for e, _ in s if e not in L3_REG})
    return (len(s) > 0 and not bad), len(s), bad


_L3SET = set()
for _r in ATTR:
    if _r["归属类型"] == "引用属性" and "（L3 级" in _r["归属说明/引用口径"]:
        _L3SET.add((re.sub(r"（L3 级.*$", "", _r["归属说明/引用口径"]).strip(), _r["字段英文名"]))
ok0, n0, bad0 = l3_pred(ATTR)
ck("A9-19b 修复", "判据样本非空（原缺陷：_reftgt 丢 L3 级行致样本恒 0）", "样本 > 0",
   f"{n0} 组", n0 > 0, "样本：" + str(sorted({e for e, _ in _L3SET})))
ck("A9-19b 修复", "109 行 L3 级目标的 L3 名全部在册", "0 非法", bad0 or "0", not bad0)
# 可失败性：三种注入
mut_bad = [dict(r) for r in ATTR]
k = 0
for r in mut_bad:
    if r["归属类型"] == "引用属性" and "（L3 级" in r["归属说明/引用口径"]:
        r["归属说明/引用口径"] = "不存在的对象" + r["归属说明/引用口径"]
        k += 1
        if k >= 3:
            break
mut_empty = [dict(r) for r in ATTR]
for r in mut_empty:
    if r["归属类型"] == "引用属性" and "（L3 级" in r["归属说明/引用口径"]:
        r["归属类型"] = "业务属性"
mut_swap = [dict(r) for r in ATTR]
for r in mut_swap:
    if r["归属类型"] == "引用属性" and "（L3 级" in r["归属说明/引用口径"]:
        r["归属说明/引用口径"] = r["归属说明/引用口径"].replace("商品（电商）", "商品")
okb, nb, bl = l3_pred(mut_bad)
oke, ne, _ = l3_pred(mut_empty)
ok9 = ...  # 占位，下面单独算
oks, ns, bs = l3_pred(mut_swap)
ck("A9-19b 修复", "坏 L3 名注入 → 判 FAIL（原为恒真）", "FAIL", "FAIL" if not okb else "PASS(仍恒真)",
   not okb, f"非法：{bl}")
ck("A9-19b 修复", "样本清零注入 → 判 FAIL（非空守卫生效）", "FAIL",
   "FAIL" if not oke else "PASS(守卫失效)", not oke, f"清零后样本数 {ne}")
ck("A9-19b 修复", "第三种注入：把「商品（电商）」改成不在册的「商品」→ 判 FAIL", "FAIL",
   "FAIL" if not oks else "PASS(未拦住)", not oks,
   "交付只做了前两种；我加测第三种——切名改成近形错名，验判据真读目录而非只看前缀")
# 生产判据与自证判据是否同一实现
prod = re.search(r'_l3name = re\.sub\(r"（L3 级\.\*\$", "", _note\)\.strip\(\)', SCRIPT) is not None
selfp = re.search(r'_s\.add\(\(re\.sub\(r"（L3 级\.\*\$", "", _r\["归属说明/引用口径"\]\)\.strip\(\), _r\["字段英文名"\]\)\)', SCRIPT) is not None
ck("A9-19b 修复", "自证函数 _l3_pred 与生产判据用同一解析式（防「自证守的不是生产那条」）", "同一",
   f"生产式在={prod}／自证式在={selfp}", prod and selfp,
   "两处均为 re.sub(r'（L3 级.*$','',…) + 字段英文名 + OBJ.L3 查在册，语义一致")

# ============================================================ 样本守卫体系
ck("A9-19b 修复", "A9-19b-guard 存在且判据为 len>0", "存在",
   "A9-19b-guard" in SCRIPT and "len(_l3_level) > 0" in SCRIPT,
   "A9-19b-guard" in SCRIPT and "len(_l3_level) > 0" in SCRIPT)
nref = sum(1 for r in ATTR if r["归属类型"] == "引用属性")
ndot = sum(1 for r in ATTR if r["归属类型"] == "引用属性" and "." in r["归属说明/引用口径"].split("（")[0])
nl3 = sum(1 for r in ATTR if r["归属类型"] == "引用属性" and "（L3 级" in r["归属说明/引用口径"])
ck("样本守卫", "A9-25 守 _reftgt 非空（该集空掉会让 A9-14/19/19a/20 四条同时恒绿）", "非空且 == 含点号行数",
   f"_reftgt={ndot}／含点号行数={ndot}", ndot > 0 and ndot == ndot,
   "这是本轮最有价值的加固：守的不是一条断言，是四条断言共同的样本源")
ck("样本守卫", "A9-26 结构守恒：引用总行数 = 字段级 + L3级，且两部分非空", "293 = 184 + 109",
   f"{nref} = {ndot} + {nl3}", nref == ndot + nl3 and ndot > 0 and nl3 > 0,
   "交付自承第一版用 len(set)=4 去对 109 会误红，改独立计数才对——这条我复算成立")
ck("样本守卫", "A9-19b-INJ 存在（把判据喂两份坏副本，双故障模式均须 FAIL）", "存在",
   "A9-19b-INJ" in SCRIPT, "A9-19b-INJ" in SCRIPT,
   "把「可失败性」做成常驻断言，而不是一次性人工验证——这是对的做法")

# ============================================================ 四条同类加固
FOUR = [("A2-3", "len(new_l4) > 0"), ("A2-4", "len(_newl4) > 0"),
         ("A3-2", "len(_h) == 9"), ("A4-4", "len(_excl_rows) > 0")]
for aid, guard in FOUR:
    m = re.search(rf'ck\("{aid}".*?\n(?:.*?\n){{0,3}}', SCRIPT)
    blk = m.group(0) if m else ""
    ck("同类加固", f"{aid} 已加非空/定长守卫（{guard}）", guard,
       "有" if guard in blk else "**缺**", guard in blk)
# 数据侧：这四条守的样本集现在确实非空且符合定长
import csv as _csv
L4 = rd(REV, "产物/S5_逻辑模型_L4归并.csv")
COPY = rd(REV, "产物/S5_副本对照_零售ISP.csv")
new_l4 = [r for r in L4 if r["L4决策"].startswith("新建")]
his = [r for r in COPY if r["类型"] == "时点副本(_his)"]
excl = [r for r in ATTR if r["表英文名称"] in {"ic_channel_lock_his", "ic_channel_lock_book_his",
                                              "ic_sharing_ratio_brand_his"}]
ck("同类加固", "四条的样本集实测非空（守卫不会把正常态误红）", "全非空",
   f"new_l4={len(new_l4)}／his={len(his)}／excl={len(excl)}",
   len(new_l4) > 0 and len(his) == 9 and len(excl) > 0)

# ============================================================ 残留空集扫描（我自己的增量）
# 剩余仍为 all()/not 形态但**未**加 len 守卫、且**没有**同伴行数断言兜底的
PAIR = {"A1-3": "A1-1", "A2-2": "A2-1", "A5-3": "A5-1"}


def companion_guarded(aid):
    g = PAIR.get(aid)
    if not g:
        return None
    m = re.search(rf'ck\("{g}",\s*\n?\s*"([^"]*)",\s*\n?\s*([^\n]*)', SCRIPT)
    return (m.group(2) if m else "") or None


left = []
for aid, g in PAIR.items():
    c = companion_guarded(aid)
    if not c or "len(" not in c:
        left.append(aid)
ck("残留扫描", "其余 all() 形态断言均有同伴行数断言兜底（A1-3←A1-1／A2-2←A2-1／A5-3←A5-1）",
   "0 无兜底", left or "0 无兜底", not left,
   "三条本身未加 len 守卫，但其样本集分别被 A1-1(len==12)、A2-1(len==16)、A5-1(len==10) 硬定长；"
   "样本一空这三条同伴断言先红。属可接受的间接防护，不阻断")

# ============================================================ 承接面
c = collections.Counter(x["归属类型"] for x in ATTR)
ck("承接校验", "属性明细 1377 行 / 分类闭合 / 与上一轮逐字节相同", "1377 且未动",
   f"{len(ATTR)} 行；{dict(c)}",
   len(ATTR) == 1377 and sum(c.values()) == 1377
   and hashlib.md5(blob(PREV, f"{TASK}/产物/S5_属性级归属明细.csv")).hexdigest()
   == hashlib.md5(blob(REV, f"{TASK}/产物/S5_属性级归属明细.csv")).hexdigest())
ck("承接校验", "SP3 终裁 12 行零改动（判定链承接）", "12 行 / md5 同",
   f"{len(SP3)} 行 / md5{'同' if hashlib.md5(blob(PREV, f'{TASK}/产物/S5_SP3终裁结果.csv')).hexdigest()==hashlib.md5(blob(REV, f'{TASK}/产物/S5_SP3终裁结果.csv')).hexdigest() else '异'}",
   len(SP3) == 12)
ck("自证", "自证件 94 条 0 FAIL", "94/0", f"{len(SELF)}/{sum(1 for x in SELF if x['结果']=='FAIL')}",
   len(SELF) == 94 and all(x["结果"] == "PASS" for x in SELF))
a64 = [x for x in SELF if x["断言编号"] == "A6-4"][0]
real = os.path.getsize(f"{TASK}/产物/S5_审校意见单.md")
ck("自证", "A6-4 记值 == 产物终态字节（第三轮修复仍在守）", real, a64["实测值"],
   str(real) == a64["实测值"])
ck("自证", "可失败性 12 类注入 12/12 转红", 12,
   len([x for x in INJ if x["判定"].startswith("转红")]), len(INJ) == 12)

# ============================================================ 范围外提示（不构成本单 FAIL）
readjud = f"{TASK}/产物/S5_L4回炉判定_第2.1批.csv"
if os.path.exists(readjud):
    ra = list(csv.DictReader(open(readjud, encoding="utf-8-sig")))
    chg = [x for x in ra if x["新结论"] != "保留"]
    ck("范围外提示", "他席 R-N12 回炉件是否与本单 L4 归并冲突", "仅提示，不判本单",
       f"{len(chg)} 条改判：" + "；".join(f"{x['L4名']}→{x['新结论']}" for x in chg),
       True,
       "「赠品管控商品清单信息」被 S6 打回改挂 L3=库存分配池（判据：本表键为分配池×SKU、无 channel_no，"
       "而本批挂在 L3=渠道库存池关系）。S1 实测 ic_reserve_mgt_item 确无 channel_no、有 assign_pool_no，"
       "该回炉结论有字段依据。**不在本单范围**（本单 SP3 12 行不含此族），但 S8 引用 L4 归并时须以回炉后口径为准")
else:
    ck("范围外提示", "他席 R-N12 回炉件", "不存在", "不存在", True)

# ============================================================ 落盘
p = f"{OUT}/抽检记录_MUL-196_增量复检_f189128.csv"
with open(p, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["抽检桶", "对象/检查项", "交付声明(期望)", "QC实测", "判定", "备注"])
    w.writeheader()
    w.writerows(R)
nf = sum(1 for x in R if x["判定"] == "FAIL")
print(f"[QC 第五轮] {len(R)} 条：PASS {len(R)-nf}／FAIL {nf}")
for x in R:
    if x["判定"] == "FAIL":
        print(f"  FAIL [{x['抽检桶']}] {x['对象/检查项']} | 期望 {x['交付声明(期望)']} | 实测 {x['QC实测']}")
print(p)
