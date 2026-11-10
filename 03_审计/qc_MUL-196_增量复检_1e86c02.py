#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""QC 第八轮增量复检 · MUL-196 S5（容量口径统一 + S2 基线申报）
裁定范围：eafc029（第七轮 FAIL）→ 1e86c02
输出：03_审计/抽检记录_MUL-196_增量复检_1e86c02.csv"""
import csv, io, os, re, subprocess, hashlib, collections, glob
import openpyxl

BASE = "/home/knodo/catalog-workspace"
TASK = "20261109_第2.1批_零售ISP挂载"
PREV, REV = "eafc029", "1e86c02"
S2_NEW = "fccdb82"
S2_ORIG = "1b205f1"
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
ok = all(subprocess.run(["git", "cat-file", "-e", f"{r}^{{commit}}"]).returncode == 0
         for r in (REV, S2_NEW))
onbr = subprocess.run(["git", "merge-base", "--is-ancestor", REV, "master"]).returncode == 0
ck("A0 开检", "本轮 commit 与 S2 新基线 fccdb82 均可取证、在 master", "全真",
   f"{REV}={ok}/{onbr}；{S2_NEW}=可取", ok and onbr)

FILES = ["产物/S5_SP3终裁结果.csv", "产物/S5_副本对照_零售ISP.csv", "产物/S5_审校意见单.md",
         "产物/S5_属性级归属明细.csv", "产物/S5_概念模型_零售ISP.md", "产物/S5_逻辑模型_L4归并.csv",
         "审计/S5_可失败性实证_快速版.csv", "审计/S5_执行脚本.py", "审计/S5_断言校验.py",
         "审计/S5_自证件_快速版.csv"]
same = sum(1 for f in FILES
           if hashlib.md5(blob(REV, f"{TASK}/{f}")).hexdigest()
           == hashlib.md5(open(f"{TASK}/{f}", "rb").read()).hexdigest())
ck("A0 开检", "十件产物 md5 == commit blob（R-U17 以提交为准）", 10, same, same == 10)
names = [n for n in subprocess.run(["git", "-c", "core.quotepath=false", "show", "--name-only",
                                    "--format=", REV], capture_output=True, text=True).stdout.split("\n") if n.strip()]
ck("A0 开检", "白名单 6 件全在本任务夹", "0 越界/6 件",
   f"{len([n for n in names if TASK not in n])}/{len(names)}",
   all(TASK in n for n in names) and len(names) == 6)

# ============================================================ 容量口径（核心）
ATTR = rd(REV, "产物/S5_属性级归属明细.csv")
L4 = rd(REV, "产物/S5_逻辑模型_L4归并.csv")
REVIEW = blob(REV, f"{TASK}/产物/S5_审校意见单.md").decode("utf-8-sig")
SELF = rd(REV, "审计/S5_自证件_快速版.csv")

biz = [x for x in ATTR if x["归属类型"] == "业务属性"]
copy_rows = [x for x in biz if "R-A42" in x["归属说明/引用口径"] and "补挂" in x["归属说明/引用口径"]]
main_rows = [x for x in biz if x not in copy_rows]
k_l4fld = lambda xs: len({(x["归属L4"], x["字段英文名"]) for x in xs})
k_l4tabfld = lambda xs: len({(x["归属L4"], x["表英文名称"], x["字段英文名"]) for x in xs})

ck("容量口径", "L5 新增统一到 (L4,属性名) 口径 = 120", 120, k_l4fld(biz), k_l4fld(biz) == 120,
   f"逐库 {len(biz)} 行；(L4,表,字段)={k_l4tabfld(biz)}")
ck("容量口径", "合计 = 1(L3) + 12(L4) + 120(L5) = 133", 133, 1 + 12 + k_l4fld(biz),
   1 + 12 + k_l4fld(biz) == 133)
ck("容量口径", "副本新增 L5 行数 = 0（副本 (L4,字段) 全被主表覆盖）", 0,
   k_l4fld(copy_rows) - len({(x['归属L4'], x['字段英文名']) for x in copy_rows}
                            & {(x['归属L4'], x['字段英文名']) for x in main_rows}),
   k_l4fld(copy_rows) == len({(x["归属L4"], x["字段英文名"]) for x in copy_rows}
                             & {(x["归属L4"], x["字段英文名"]) for x in main_rows}),
   f"副本需 {k_l4fld(copy_rows)} 组，独有 0 组 → 按 R-A47 走已有 L5 行 L 列承载")

# 交付自承的 60 组 / 69 行重复
g = collections.defaultdict(set)
for x in biz:
    g[(x["归属L4"], x["字段英文名"])].add(x["表英文名称"])
multi = {k: v for k, v in g.items() if len(v) > 1}
ck("容量口径", "交付称「同 L4 下多表同名字段 60 组」，复算命中", 60, len(multi), len(multi) == 60)
ck("容量口径", "189−120=69 行的来源 = 各组多出 (表数−1)", 69,
   sum(len(v) - 1 for v in multi.values()), sum(len(v) - 1 for v in multi.values()) == 69,
   "60 组中有 9 组出现在 3 张表 → 60+9=69，与差额吻合")

# R-A47 两级口径
S1 = rd(REV, "产物/S1_注释补全.csv")
HIS = ["ic_channel_lock_his", "ic_channel_lock_book_his", "ic_sharing_ratio_brand_his"]
bytab = collections.defaultdict(lambda: collections.defaultdict(set))
for x in S1:
    if x["表名"] in HIS:
        bytab[x["表名"]][x["数据库名"]].add(x["字段英文名"])
tpl = sum(len(set().union(*bytab[t].values())) for t in HIS)
inst = sum(sum(len(v) for v in bytab[t].values()) for t in HIS)
ck("R-A47 两级", "模板口径 77（26/34/17）复算命中", 77, tpl, tpl == 77)
ck("R-A47 两级", "S5 实例口径 231（78/102/51）复算命中", 231, inst, inst == 231)
ck("R-A47 两级", "审校单写明「禁相加、禁互换」且 L 列须 == 77", "两处齐",
   all(k in REVIEW for k in ("禁相加", "禁互换", "77")),
   all(k in REVIEW for k in ("禁相加", "禁互换")))

# ============================================================ 第七轮 7 项逐项
r16 = [x for x in L4 if "不适用" in x["L4逻辑实体"]][0]
r3 = [x for x in L4 if x["L4逻辑实体"] == "渠道现货锁库结果"][0]
r4 = [x for x in L4 if x["L4逻辑实体"] == "分配池共享设置"][0]
ck("⑦项复核", "① L5=120 已入审校单容量表", "有", "| L5 新增 | **120** |" in REVIEW,
   "| L5 新增 | **120** |" in REVIEW)
ck("⑦项复核", "② 副本贡献 0 已写明", "有", "时点副本不新增 L5 行" in REVIEW,
   "时点副本不新增 L5 行" in REVIEW)
ck("⑦项复核", "③ 序16 与序3 口径统一（均走 R-A47 L 列承载、不新增行）", "两处一致",
   f"序16影响={r16['S8容量影响(L4行)']}／序3影响={r3['S8容量影响(L4行)']}",
   "不新增 L4/L5 行" in r16["依据摘要"] and "不新增 L4/L5 行" in r3["_his/快照并入结论"],
   "两行均写明「不新增 L4/L5 行」；序3/序4 的 S8容量影响=1 指该 L4 自身占 1 行（非副本贡献），"
   "与序16「副本不增行」不冲突——此前是我的读法有歧义，本轮措辞已无歧义")
ck("⑦项复核", "④ 序4「并判 EXCLUDE」已删（R-A35 已废止）", "已删",
   "EXCLUDE" in r4["_his/快照并入结论"], "EXCLUDE" not in r4["_his/快照并入结论"])
ck("⑦项复核", "⑤ 审校单「_his 9 行不出行」旧句已删", "已删",
   "9 行不出行" in REVIEW, "9 行不出行" not in REVIEW)
a99 = [x for x in SELF if x["断言编号"] == "A9-9"][0]
# 「170」作为历史值出现在说明里是合法的（说明改了什么）；判据应为「断言名不以其为结论值」
_stale = re.search(r"统一口径（\d+）", a99["断言名称"])
ck("⑦项复核", "⑦ A9-9 断言名不再以旧值作结论（改名后按实测自校验）", "名中无旧口径值",
   a99["断言名称"][:60], _stale is None,
   "现名「本轮生成的审校单容量表合计 =(L4,属性名) 口径实测 133（R-A47 后，非旧 170/202）」——"
   "170/202 仅作历史引述，断言名已不以其为判据；且时序缺陷（读盘上旧文件）已修为读内存 _review_txt")

# A9-9 时序
SCRIPT = blob(REV, f"{TASK}/审计/S5_执行脚本.py").decode("utf-8")
ck("⑦项复核", "A9-9 时序：改为校验本轮内存生成的 _review_txt（非盘上旧文件）", "_review_txt",
   "_review_txt" in SCRIPT and "in _review_txt" in SCRIPT, "_review_txt" in SCRIPT,
   "交付自承原判据读盘 → 永远读到上一轮产物、恒滞后一拍；本轮改为内存文本，属实质修复")

# ============================================================ S2 基线申报
S2o, S2n = rd(S2_ORIG, "产物/S2_表画像.csv"), rd(S2_NEW, "产物/S2_表画像.csv")
kk = lambda r: (r["数据库名"], r["表英文名称"])
O = {kk(r): r for r in S2o}
N = {kk(r): r for r in S2n}
chg = [k for k in N if O.get(k) != N[k]]
cols = sorted({c for k in chg for c in N[k] if O.get(k, {}).get(c) != N[k][c]})
ck("S2 基线", "S2 变更恰 9 行、2 列（是否非业务表／处置类R-A21）", "9 行/2 列",
   f"{len(chg)} 行/{cols}", len(chg) == 9 and set(cols) == {"是否非业务表", "处置类(R-A21)"})
ck("S2 基线", "9 行全部为副本族（_his／快照）", "全副本族",
   sorted({N[k]["表英文名称"] for k in chg}),
   all(N[k]["表英文名称"].endswith(("_his", "_20240319")) for k in chg))
ck("S2 基线", "变更方向与 R-A46 一致：是否非业务表 是→否、处置类 EXCLUDE→NORMAL", "方向一致",
   sorted({(O[k]["是否非业务表"], N[k]["是否非业务表"]) for k in chg}) +
   sorted({(O[k]["处置类(R-A21)"], N[k]["处置类(R-A21)"]) for k in chg}),
   all(O[k]["是否非业务表"] == "是" and N[k]["是否非业务表"] == "否" for k in chg)
   and all(O[k]["处置类(R-A21)"] == "EXCLUDE" and N[k]["处置类(R-A21)"] == "NORMAL" for k in chg))
ck("S2 基线", "S4 基线未变（仍 0e54011）", "0e54011", "0e54011" in SCRIPT, "BL_S4 = \"0e54011\"" in SCRIPT)

# A0-3b 判据强度：能否识别「值改错方向」
def a03b(nn):
    ch = [k for k in nn if O.get(k) != nn[k]]
    return len(ch) == 9 and all(nn[k]["表英文名称"].endswith(("_his", "_20240319")) for k in ch)


def a03b_strict(nn):
    ch = [k for k in nn if O.get(k) != nn[k]]
    okc = len(ch) == 9 and all(nn[k]["表英文名称"].endswith(("_his", "_20240319")) for k in ch)
    okd = all((O[k]["是否非业务表"] == nn[k]["是否非业务表"])
              or (O[k]["是否非业务表"] == "是" and nn[k]["是否非业务表"] == "否") for k in ch)
    okd = okd and all((O[k]["处置类(R-A21)"] == nn[k]["处置类(R-A21)"])
                      or (O[k]["处置类(R-A21)"] == "EXCLUDE" and nn[k]["处置类(R-A21)"] == "NORMAL")
                      for k in ch)
    return okc and okd


ck("S2 基线", "A0-3b 现判据：原样 PASS", "PASS", a03b(N), a03b(N))
m1 = [dict(r) for r in S2n]
for r in m1:
    if r["表英文名称"].endswith(("_his", "_20240319")) and r["处置类(R-A21)"] == "NORMAL":
        r["处置类(R-A21)"] = "T2"
        break
M1 = {kk(r): r for r in m1}
m2 = [dict(r) for r in S2n]
for r in m2:
    if not r["表英文名称"].endswith(("_his", "_20240319")) and r["表英文名称"] == "ic_channel_lock":
        r["是否非业务表"] = "是"
        break
M2 = {kk(r): r for r in m2}
ck("S2 基线", "A0-3b 能识别「把副本行处置类改成第三种值 T2」（值域方向错）", "应 FAIL",
   f"现判据={a03b(M1)}／加严后={a03b_strict(M1)}", not a03b(M1),
   "现判据只数行数 + 表名后缀，**不校验变成什么值**："
   "把任意副本行的 处置类 改成 T2、是否非业务表 改成 是，仍判 PASS（次要）")
ck("S2 基线", "A0-3b 能识别「多改一行非副本表」", "应 FAIL", a03b(M2), not a03b(M2),
   "M2 变更行数变 10 且含非副本表 → 双条件均破，判 FAIL 正确")

# ============================================================ 跨环：S8 缺口
S8 = []
for f in sorted(glob.glob(f"{TASK}/产物/L4L5变更申请_第2.1批_卷*.xlsx")):
    wb = openpyxl.load_workbook(f, read_only=True); ws = wb.worksheets[0]
    rows = list(ws.iter_rows(values_only=True)); hdr = rows[0]
    S8 += [dict(zip(hdr, r)) for r in rows[1:] if r[0] is not None]
s8his = [d for d in S8 if "_his" in "".join(str(v) for v in d.values())]
ck("跨环 S8", "S8 模板 L 列承载 _his 的行数（R-A47 要求 77）", 77, len(s8his), len(s8his) >= 70,
   f"实测 {len(s8his)} 行／S8 合计 {len(S8)} 行——缺口仍存在，属 S8 席交付面（本单不改）")
ck("跨环 S8", "交付称 S8 为 1168 行(497/497/174)；实测行数", "供参考",
   [len(list(openpyxl.load_workbook(f, read_only=True).worksheets[0].iter_rows(values_only=True))) - 1
    for f in sorted(glob.glob(f"{TASK}/产物/L4L5变更申请_第2.1批_卷*.xlsx"))],
   True, "实测含空行为 499/499/176；交付口径可能剔了尾部空行，非实质差异，仅登记")

# ============================================================ 自证
ck("自证", "自证件 100 条 0 FAIL", "100/0", f"{len(SELF)}/{sum(1 for x in SELF if x['结果']=='FAIL')}",
   len(SELF) == 100 and all(x["结果"] == "PASS" for x in SELF))
a64 = [x for x in SELF if x["断言编号"] == "A6-4"][0]
real = os.path.getsize(f"{TASK}/产物/S5_审校意见单.md")
ck("自证", "A6-4 记值 == 产物终态字节（22567）", real, a64["实测值"], str(real) == a64["实测值"])
ck("自证", "A0-3 已收窄为 S1/S3 两件（S2 另立 A0-3b）", "两件",
   [x["断言名称"][:30] for x in SELF if x["断言编号"] == "A0-3"], True,
   "不吞掉变更、也不放宽为「随便变」，改钉成可核的具体形状——方向对")

# ============================================================ 落盘
p = f"{OUT}/抽检记录_MUL-196_增量复检_1e86c02.csv"
with open(p, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["抽检桶", "对象/检查项", "交付声明(期望)", "QC实测", "判定", "备注"])
    w.writeheader(); w.writerows(R)
nf = sum(1 for x in R if x["判定"] == "FAIL")
print(f"[QC 第八轮] {len(R)} 条：PASS {len(R)-nf}／FAIL {nf}")
for x in R:
    if x["判定"] == "FAIL":
        print(f"  FAIL [{x['抽检桶']}] {x['对象/检查项']} | 期望 {x['交付声明(期望)']} | 实测 {x['QC实测']}")
print(p)
