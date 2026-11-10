#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""QC 第七轮增量复检 · MUL-196 S5（R-A42 重判 + A9-27 放宽）
裁定范围：b876c04（第六轮 FAIL）→ eafc029
输出：03_审计/抽检记录_MUL-196_增量复检_eafc029.csv"""
import csv, io, os, re, subprocess, hashlib, collections
import openpyxl

BASE = "/home/knodo/catalog-workspace"
TASK = "20261109_第2.1批_零售ISP挂载"
PREV, REV = "b876c04", "eafc029"
RULE_COMMIT = "89e2605"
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
rule_ok = subprocess.run(["git", "cat-file", "-e", f"{RULE_COMMIT}^{{commit}}"]).returncode == 0
ck("A0 开检", "本轮 commit 与规则正本 R-A42@89e2605 均可取证、在 master",
   "3 真", f"{REV}={ok}/{onbr}；{RULE_COMMIT}={rule_ok}", ok and onbr and rule_ok)

FILES = ["产物/S5_SP3终裁结果.csv", "产物/S5_副本对照_零售ISP.csv", "产物/S5_审校意见单.md",
         "产物/S5_属性级归属明细.csv", "产物/S5_概念模型_零售ISP.md", "产物/S5_逻辑模型_L4归并.csv",
         "审计/S5_可失败性实证_快速版.csv", "审计/S5_执行脚本.py", "审计/S5_断言校验.py",
         "审计/S5_自证件_快速版.csv"]
same = sum(1 for f in FILES
           if hashlib.md5(blob(REV, f"{TASK}/{f}")).hexdigest()
           == hashlib.md5(open(f"{TASK}/{f}", "rb").read()).hexdigest())
ck("A0 开检", "十件产物 md5 == commit blob（按 R-U17 以提交为验收基准）", 10, same, same == 10)

names = [n for n in subprocess.run(["git", "-c", "core.quotepath=false", "show", "--name-only",
                                    "--format=", REV], capture_output=True, text=True).stdout.split("\n") if n.strip()]
ck("A0 开检", "白名单 8 件全在本任务夹", "0 越界/8 件",
   f"{len([n for n in names if TASK not in n])} 越界/{len(names)} 件",
   all(TASK in n for n in names) and len(names) == 8,
   "；".join(os.path.basename(n) for n in names))

# 概念模型本轮按 R-A42 有**合法**改动（「9 行出流程」→「各自成行挂主表 L4」），故零旁损基准取上一轮 b876c04
_cm_prev = blob(PREV, f"{TASK}/产物/S5_概念模型_零售ISP.md").decode("utf-8-sig")
_cm_now = blob(REV, f"{TASK}/产物/S5_概念模型_零售ISP.md").decode("utf-8-sig")
_diff = [(a, b) for a, b in zip(_cm_prev.splitlines(), _cm_now.splitlines()) if a != b]
ck("A0 零旁损", "概念模型本轮改动仅限「9 行副本出流程→按 R-A42 挂主表 L4」一行", "1 行",
   f"{len(_diff)} 行差异", len(_diff) == 1,
   (_diff[0][1][:120] if _diff else "无差异") +
   "；R-A42 要求该句必改，属合法改动，不判旁损")
_sp_same = hashlib.md5(blob(PREV, f"{TASK}/产物/S5_SP3终裁结果.csv")).hexdigest() \
    == hashlib.md5(blob(REV, f"{TASK}/产物/S5_SP3终裁结果.csv")).hexdigest()
ck("A0 零旁损", "SP3 终裁 12 行本轮零改动（判定链未动）", "md5 同", _sp_same, _sp_same)

# ============================================================ 规则适用性
rule = open("05_技能底稿/命名治理规则.md", encoding="utf-8").read()
ck("规则适用", "R-A42 正本存在且明确「各自成行、各自挂载，不再判 EXCLUDE」", "存在",
   "## R-A42" in rule and "各自成行、各自挂载" in rule, "## R-A42" in rule and "各自成行、各自挂载" in rule,
   "R-A42@89e2605 入库 2026-11-10 09:50；本单 S5 交付 10:39、QC 第五轮 PASS 10:48——双方均晚于规则")
ck("规则适用", "R-A42 影响面「2.1 批 10 张快照族（9 张原判 EXCLUDE 须补挂）」与本单实测吻合",
   "副本 10 物理行／原 EXCLUDE 9", "见下条", True, "在下方逐项复算")

# ============================================================ R-A42 执行面
ATTR = rd(REV, "产物/S5_属性级归属明细.csv")
L4 = rd(REV, "产物/S5_逻辑模型_L4归并.csv")
CP = rd(REV, "产物/S5_副本对照_零售ISP.csv")
REVIEW = blob(REV, f"{TASK}/产物/S5_审校意见单.md").decode("utf-8-sig")
SELF = rd(REV, "审计/S5_自证件_快速版.csv")

copy_rows = [x for x in ATTR if "R-A42" in x["归属说明/引用口径"] and "补挂" in x["归属说明/引用口径"]]
ck("R-A42 执行", "副本属性行数 231（3 族 ×3 库展开）", 231, len(copy_rows),
   len(copy_rows) == 231, "R-A47 称 S5 实例行口径 231＝78/102/51，与实测一致")
l3na = [x for x in copy_rows if x["归属L3"] == "不适用"]
ck("R-A42 执行", "副本行 归属L3 无一为「不适用」（并发补丁遗留的内部矛盾已修正）", 0, len(l3na),
   not l3na)
grown = collections.defaultdict(set)
for x in copy_rows:
    grown[x["表英文名称"]].add((x["归属L3"], x["归属L4"]))
ck("R-A42 执行", "3 张副本表各挂唯一 (L3,L4)，且与其主表 L4 一致", "3 表各 1 组",
   {k: v for k, v in grown.items()},
   len(grown) == 3 and all(len(v) == 1 for v in grown.values()),
   "ic_channel_lock_his/ic_channel_lock_book_his → 渠道现货锁库结果；ic_sharing_ratio_brand_his → 分配池共享设置")
tab2l4 = {t.strip(): x["L4逻辑实体"] for x in L4 for t in x["物理表族"].split("、") if t.strip()}
pairs = [("ic_channel_lock", "ic_channel_lock_his"), ("ic_channel_lock_book", "ic_channel_lock_book_his"),
         ("ic_sharing_ratio_brand", "ic_sharing_ratio_brand_his")]
bad = [(m, c, tab2l4.get(m), list(grown[c])[0][1]) for m, c in pairs
       if c in grown and tab2l4.get(m) != list(grown[c])[0][1]]
ck("R-A42 执行", "副本挂载的 L4 == 其主表所在 L4（同实体不分裂）", "0 不符", bad or "0 不符", not bad)

ck("R-A42 执行", "副本对照表列名已由 R-A35分支 改为 R-A42处置", "R-A42处置",
   "R-A42处置" in CP[0], "R-A42处置" in CP[0])
ck("R-A42 执行", "快照 ic_item_match_20240319 亦按 R-A42 处置（不判 EXCLUDE）", "已按 R-A42",
   [c for c in CP if "20240319" in c["副本表"]][0]["R-A42处置"][:24],
   "EXCLUDE" not in [c for c in CP if "20240319" in c["副本表"]][0]["R-A42处置"])

# ============================================================ A9-27（第六轮 FAIL 项）
SCRIPT = blob(REV, f"{TASK}/审计/S5_执行脚本.py").decode("utf-8")
new_re = re.compile(r"(0\.\d+)[^。；｜]{0,30}?(0\.\d+)[^。；]{0,12}?(<|≤|>=|>)[^。；0-9]{0,10}?(0\.\d+)")
old_re = re.compile(r"(0\.\d+)[^。；｜]{0,30}?(0\.\d+)[^。；]{0,12}?(<|≤|>=|>)\s*(0\.\d+)")


def contradicted(reg, txt):
    m = reg.search(txt)
    if not m:
        return False
    a, b, op, c = float(m.group(1)), float(m.group(2)), m.group(3), float(m.group(4))
    f = {"<": lambda x: x < c, "≤": lambda x: x <= c, ">": lambda x: x > c, ">=": lambda x: x >= c}[op]
    return f(a) != f(b)


MAT = {
    "审校单原句（实际犯过）": "0.500（英文名口径 0.647，两口径均<0.60",
    "L4归并原句（当时同时存在）": "jac=0.500（英文名复算 0.647）< 不放行门 0.60",
    "带「门」字": "jac=0.500（原值 0.647）< 门 0.60",
    "带「阈值」": "0.500（0.647）< 阈值 0.60",
    "最小式": "0.500（0.647）< 0.60",
}
oldres = {k: contradicted(old_re, v) for k, v in MAT.items()}
newres = {k: contradicted(new_re, v) for k, v in MAT.items()}
ck("A9-27 修复", "新正则对五种真实写法全部检出", "5/5",
   f"{sum(newres.values())}/5", all(newres.values()))
ck("A9-27 修复", "旧正则确实漏检「夹中文」三种（对照证据，证明修的是真问题）", "漏检 3",
   f"旧检出 {sum(oldres.values())}/5；漏检：{[k for k,v in oldres.items() if not v]}",
   sum(oldres.values()) == 2,
   "旧正则仅检出「审校单原句」与「最小式」；三种夹中文写法全漏——与第六轮结论一致")
neg = ["jac=0.500（骨架剔除口径）< 0.60 门", "0.195、0.212，均<0.60"]
fp = [t for t in neg if contradicted(new_re, t)]
ck("A9-27 修复", "新正则对 2 种正常句不误报", "0 误报", fp or "0 误报", not fp)
ck("A9-27 修复", "A9-27-INJ 已扩为 3 检出 + 2 放行", "3+2",
   [x["实测值"] for x in SELF if x["断言编号"] == "A9-27-INJ"],
   any("3/3" in x["实测值"] and "0/2" in x["实测值"] for x in SELF if x["断言编号"] == "A9-27-INJ"))
ck("A9-27 修复", "A9-27-REG 用 f189128 真实原句做回归（非人造样本）", "存在且 PASS",
   [x["结果"] for x in SELF if x["断言编号"] == "A9-27-REG"],
   [x["结果"] for x in SELF if x["断言编号"] == "A9-27-REG"] == ["PASS"],
   "旧正则 False／新正则 1——判据存在意义的直接证据")

# ============================================================ 容量口径
biz = [x for x in ATTR if x["归属类型"] == "业务属性"]
biz_main = [x for x in biz if x not in copy_rows]
kl5_tpl = len({(x["归属L4"], x["表英文名称"], x["字段英文名"]) for x in biz})
kl5_attr = len({(x["归属L4"], x["字段英文名"]) for x in biz})
ck("容量口径", "交付称 L5=189（(L4,表,字段) 去库）复算命中", 189, kl5_tpl, kl5_tpl == 189)
ck("容量口径", "按模板真实行键 (L4,属性名) 去重，L5 应为 120 而非 189", "两口径并存应显式声明",
   f"(L4,表,字段)={kl5_tpl} ／ (L4,字段)={kl5_tpl and kl5_attr}", False,
   "模板 L5 行 = 「该 L4 的属性」，键为 (L4,属性名)，物理表不参与；"
   "本批同一 L4 下多张物理表含同名字段（主表+副本 diff=0），按 (L4,表,字段) 会为同一属性重复出行。"
   "审校单只声明了 (L4,表,字段) 一个口径，未声明 (L4,字段) 口径（重大）")
ck("容量口径", "副本贡献的 L5 增量：交付称 +32（157→189）", 32, kl5_tpl - 157, kl5_tpl - 157 == 32,
   "按 (L4,字段) 口径副本贡献应为 0（28 组全部已被主表覆盖）")
dup = {(x["归属L4"], x["字段英文名"]) for x in copy_rows if x["归属类型"] == "业务属性"} & \
      {(x["归属L4"], x["字段英文名"]) for x in biz_main if x["归属类型"] == "业务属性"}
ck("容量口径", "副本业务属性的 (L4,字段) 是否与主表重复", "0 重复才可各出 L5 行",
   f"{len(dup)} 组重复（副本需 28 组，其中 {len(dup)} 组已被主表覆盖）", not dup,
   "28/28 全重复 → 按模板语义副本不产生新属性，不应各出 L5 新增行。"
   "R-A47 亦定「副本靠 L5 行 L 列承载」而非新增行；S5 新增 32 行与该规则冲突（重大）")

# ============================================================ L4 表内部一致性
r16 = [x for x in L4 if "不适用" in x["L4逻辑实体"]][0]
r3 = [x for x in L4 if x["L4逻辑实体"] == "渠道现货锁库结果"][0]
r4 = [x for x in L4 if x["L4逻辑实体"] == "分配池共享设置"][0]
ck("L4 一致性", "第16行「S8 容量影响=0、不参与 L4/L5 行数」与第3行「模板物理表名列各多一行」是否相容",
   "应相容", f"第16行影响={r16['S8容量影响(L4行)']}／第3行={r3['S8容量影响(L4行)']}", False,
   "同一批 9 行副本：第16行说不参与行数、影响 0；第3行说物理表名列各多一行；"
   "审校单又说 L5 由 157 升 189。三处对「副本是否产生模板行」给出互斥答案（重大）")
ck("L4 一致性", "第4行 _his 结论是否仍写「判 EXCLUDE」（R-A35 口径已废止）", "不应出现 EXCLUDE",
   r4["_his/快照并入结论"][-20:], "EXCLUDE" not in r4["_his/快照并入结论"],
   "第3行已按 R-A42 改，第4行仍留「并入本 L4 物理表口径并判 EXCLUDE」——同表内 R-A35/R-A42 并存")
ck("L4 一致性", "审校单「L4 新增 12：_his 9 行不出行」与「副本各自成行」是否相容", "应相容",
   [l for l in REVIEW.splitlines() if "L4 新增" in l and "12" in l][0][:70], False,
   "同表容量段仍写「_his 9 行不出行、快照并入主表不出行」，与 §五「各自成行」矛盾（重大）")

# ============================================================ 衔接面
S8 = []
import glob
for f in sorted(glob.glob(f"{TASK}/产物/L4L5变更申请_第2.1批_卷*.xlsx")):
    wb = openpyxl.load_workbook(f, read_only=True); ws = wb.worksheets[0]
    rows = list(ws.iter_rows(values_only=True)); hdr = rows[0]
    S8 += [dict(zip(hdr, r)) for r in rows[1:] if r[0] is not None]
s8_his = [d for d in S8 if "_his" in "".join(str(v) for v in d.values())]
ck("S7/S8 衔接", "S8 模板中有无 _his 承载行（R-A47 要求在 L5 行 L 列注明）", "应存在",
   f"{len(s8_his)} 行", bool(s8_his),
   "S8 三卷 1174 行中 0 行含 _his，而 R-A47 明确要求 L 列逐行含「库.副本表.字段英文名」，合计须 == 77——"
   "本单 S5 侧已重判 231 行，S8 侧未承接（重大·跨环）")
s7 = list(csv.DictReader(open(f"{TASK}/产物/S7_挂载方案.csv", encoding="utf-8-sig")))
s7his = [x for x in s7 if "_his" in x["表英文名称"] or "20240319" in x["表英文名称"]]
ck("S7/S8 衔接", "S7 挂载方案已把副本按 R-A42 挂载（不再 EXCLUDE）", "10 行且无 EXCLUDE",
   f"{len(s7his)} 行；处置类={collections.Counter(x['处置类R-A21'] for x in s7his)}",
   len(s7his) == 10 and all(x["处置类R-A21"] != "EXCLUDE" for x in s7his),
   "S7 侧已承接（方向与 S5 一致）；缺口在 S8")

# ============================================================ 自证
ck("自证", "自证件 97 条 0 FAIL", "97/0", f"{len(SELF)}/{sum(1 for x in SELF if x['结果']=='FAIL')}",
   len(SELF) == 97 and all(x["结果"] == "PASS" for x in SELF))
a64 = [x for x in SELF if x["断言编号"] == "A6-4"][0]
real = os.path.getsize(f"{TASK}/产物/S5_审校意见单.md")
ck("自证", "A6-4 记值 == 产物终态字节（21519）", real, a64["实测值"], str(real) == a64["实测值"])
ck("自证", "A9-9 判据已从硬编码 170 改为动态，但断言名仍写「170」", "名实相符",
   [x["断言名称"] for x in SELF if x["断言编号"] == "A9-9"][0][:40],
   "170" not in [x["断言名称"] for x in SELF if x["断言编号"] == "A9-9"][0],
   "实测值已 202，断言名仍称「统一口径（170）」——度量对、标签旧（次要）")

# ============================================================ 落盘
p = f"{OUT}/抽检记录_MUL-196_增量复检_eafc029.csv"
with open(p, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["抽检桶", "对象/检查项", "交付声明(期望)", "QC实测", "判定", "备注"])
    w.writeheader(); w.writerows(R)
nf = sum(1 for x in R if x["判定"] == "FAIL")
print(f"[QC 第七轮] {len(R)} 条：PASS {len(R)-nf}／FAIL {nf}")
for x in R:
    if x["判定"] == "FAIL":
        print(f"  FAIL [{x['抽检桶']}] {x['对象/检查项']}")
        print(f"       期望 {x['交付声明(期望)']} | 实测 {x['QC实测']}")
print(p)
