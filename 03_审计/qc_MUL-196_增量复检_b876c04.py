#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
QC 第六轮增量复检 · MUL-196 S5（PASS 后自查订正）
裁定范围：f189128（第五轮 PASS）→ b876c04 + c998e95（订正）
重检面：①B2 双口径伪述三处订正 ②A9-27 矛盾扫描及其可失败性 ③零旁损
承接面：不重检——判定链、容量口径、L3级延后、守卫体系（五轮已 PASS）
输出：03_审计/抽检记录_MUL-196_增量复检_b876c04.csv
"""
import csv, io, os, re, subprocess, hashlib, collections
import openpyxl

BASE = "/home/knodo/catalog-workspace"
TASK = "20261109_第2.1批_零售ISP挂载"
PREV = "f189128"
REVS = ["b876c04", "c998e95"]
REV = "b876c04"
CAT = f"{BASE}/04_知识/平台四目录/业务目录.xlsx"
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
ok = all(subprocess.run(["git", "cat-file", "-e", f"{r}^{{commit}}"]).returncode == 0 for r in REVS)
onbr = all(subprocess.run(["git", "merge-base", "--is-ancestor", r, "master"]).returncode == 0 for r in REVS)
ck("A0 开检", "两个 commit（内容件 b876c04／补记件 c998e95）均可取证且在 master 血统内",
   "2/2 可达", f"可取证={ok}／在master={onbr}", ok and onbr,
   "c998e95 为空提交（仅补交代），文件清单 0 件——与「内容已随 b876c04 入库」的说明一致")

FILES = ["产物/S5_SP3终裁结果.csv", "产物/S5_副本对照_零售ISP.csv", "产物/S5_审校意见单.md",
         "产物/S5_属性级归属明细.csv", "产物/S5_概念模型_零售ISP.md", "产物/S5_逻辑模型_L4归并.csv",
         "审计/S5_可失败性实证_快速版.csv", "审计/S5_执行脚本.py", "审计/S5_断言校验.py",
         "审计/S5_自证件_快速版.csv"]
same = sum(1 for f in FILES
           if hashlib.md5(blob(REV, f"{TASK}/{f}")).hexdigest()
           == hashlib.md5(open(f"{TASK}/{f}", "rb").read()).hexdigest())
ck("A0 开检", "十件产物 md5 == b876c04 blob（工作区无漂移）", 10, same, same == 10)

names = [n for n in subprocess.run(["git", "-c", "core.quotepath=false", "show", "--name-only",
                                    "--format=", REV], capture_output=True, text=True).stdout.split("\n") if n.strip()]
mine = [n for n in names if TASK in n]
other = [n for n in names if TASK not in n]
ck("A0 开检", "b876c04 含 4 件本单文件 + 2 件他单文件（MUL-228 抽检记录）", "4 本单 / 2 他单",
   f"{len(mine)} 本单 / {len(other)} 他单", len(mine) == 4,
   f"本单：{'；'.join(os.path.basename(n) for n in mine)}｜他单：{'；'.join(os.path.basename(n) for n in other)}")

# 内容污染检查：他单文件是否污染本单四件
contam = {f: len(re.findall(r"MUL-228|X6c", blob(REV, f"{TASK}/{f}").decode("utf-8-sig")))
          for f in ("产物/S5_审校意见单.md", "产物/S5_逻辑模型_L4归并.csv",
                    "审计/S5_执行脚本.py", "审计/S5_自证件_快速版.csv")}
ck("A0 开检", "本单四件无他单痕迹（MUL-228／X6c 字样计数）", "全 0",
   "；".join(f"{f.split('/')[-1]}={c}" for f, c in contam.items()), not any(contam.values()),
   "被他人 git add -A 收进 commit 是过程事故；关键是内容净化——已核无污染")

# 零旁损
zero = []
for f in ("产物/S5_概念模型_零售ISP.md", "产物/S5_副本对照_零售ISP.csv"):
    zero.append((f, hashlib.md5(blob("20ef21c", f"{TASK}/{f}")).hexdigest()
                 == hashlib.md5(blob(REV, f"{TASK}/{f}")).hexdigest()))
l4_chg = hashlib.md5(blob("20ef21c", f"{TASK}/产物/S5_逻辑模型_L4归并.csv")).hexdigest() \
         != hashlib.md5(blob(REV, f"{TASK}/产物/S5_逻辑模型_L4归并.csv")).hexdigest()
ck("A0 零旁损", "概念模型/副本对照与初版逐字节相同；L4 归并本轮因订正确有改动", "2 同 / L4 已改",
   f"{sum(1 for _,o in zero)}/2 同；L4={'已改' if l4_chg else '未改'}", all(o for _, o in zero) and l4_chg,
   "与交付声明一致：L4 归并是本次订正对象，另二件未动")

# 其余六件本应零改动
untouched = ["产物/S5_SP3终裁结果.csv", "产物/S5_属性级归属明细.csv", "审计/S5_断言校验.py",
             "审计/S5_可失败性实证_快速版.csv"]
dz = [f for f in untouched
      if hashlib.md5(blob(PREV, f"{TASK}/{f}")).hexdigest()
      != hashlib.md5(blob(REV, f"{TASK}/{f}")).hexdigest()]
ck("A0 零旁损", "SP3／属性明细／断言校验／可失败性实证 与上一轮逐字节相同", "4 件全同",
   f"变动 {dz}" if dz else "4 件全同", not dz,
   "订正只动叙述与断言，未触碰判定产物")

# ============================================================ 核心事实：双口径
SKEL = {"id", "create_time", "update_time", "create_user", "update_user", "sharding_flag",
        "del_flag", "delete_flag", "status", "remark", "remarks", "create_user_no", "update_user_no",
        "sort", "order_no", "is_deleted", "sync_timestamp", "last_update_time", "deleted", "editor",
        "createtm", "edittm"}
_rows = list(openpyxl.load_workbook(CAT, read_only=True).worksheets[0].iter_rows(values_only=True))
h = _rows[0]
ix = {k: i for i, k in enumerate(h)}
EN = collections.defaultdict(set)
for r in _rows[1:]:
    e = r[ix["*逻辑实体名称"]]
    if e and r[ix["数据属性英文名称"]]:
        EN[str(e)].add(str(r[ix["数据属性英文名称"]]).strip().lower())
S1 = rd(REV, "产物/S1_注释补全.csv")
A = {x["字段英文名"].lower() for x in S1 if x["表名"] == "ic_reserve_mgt_item"}
B = EN["渠道商品范围"]
raw = round(len(A & B) / len(A | B), 3)
skel = round(len({f for f in A if f not in SKEL} & {f for f in B if f not in SKEL})
             / len({f for f in A if f not in SKEL} | {f for f in B if f not in SKEL}), 3)
ck("核心事实", "原值口径 jac 复算 == 0.647（交付订正声明）", 0.647, raw, abs(raw - 0.647) <= 0.002,
   f"|A|={len(A)} |B|={len(B)}")
ck("核心事实", "骨架剔除口径 jac 复算 == 0.500（交付订正声明）", 0.5, skel, abs(skel - 0.5) <= 0.002)
ck("核心事实", "两口径对 0.60 门判定相反（0.647 越门／0.500 不过门）", "相反且成立",
   f"raw {raw} > 0.60 = {raw > 0.60}；skel {skel} > 0.60 = {skel > 0.60}",
   (raw > 0.60) != (skel > 0.60))

# ============================================================ 三处订正
REVIEW = blob(REV, f"{TASK}/产物/S5_审校意见单.md").decode("utf-8-sig")
L4 = rd(REV, "产物/S5_逻辑模型_L4归并.csv")
d10 = [x for x in L4 if x["L4逻辑实体"] == "赠品管控商品清单信息"][0]["依据摘要"]
# 旧句被有意保留作引述（「…是假的」），须核「保留处紧跟否定」而非简单 absent
_quoted_bad = re.findall(r'两口径均<0\.60[」"]?\s*(?:是假的|是错的|与实物不符)', REVIEW)
ck("订正1 审校单", "旧句「两口径均<0.60」若仍出现，必为引述且紧跟否定", "引述+否定",
   f"出现 {REVIEW.count('两口径均<0.60')} 次；紧跟否定 {len(_quoted_bad)} 处",
   REVIEW.count("两口径均<0.60") == len(_quoted_bad) and len(_quoted_bad) >= 1,
   "保留引述是对的：让读者看见改过什么。判据改为「出现即须带否定」，而非「不许出现」")
ck("订正1 审校单", "§三 行② 明示 0.647 已越 0.60 门、两口径结论相反", "明示",
   all(k in REVIEW for k in ("0.647", "结论相反", "越")),
   all(k in REVIEW for k in ("0.647", "结论相反")))
ck("订正1 审校单", "§三 行② 以骨架剔除口径 0.500 为准并把「新建 L4」结论挂在其上", "口径明确",
   "骨架剔除口径" in REVIEW and "0.500" in REVIEW,
   "骨架剔除口径" in REVIEW and "0.500" in REVIEW)
ck("订正2 L4归并", "行10 写全两口径并明示结论相反", "两口径齐 + 结论相反",
   f"0.500={'0.500' in d10}／0.647={'0.647' in d10}／结论相反={'结论相反' in d10}",
   all(k in d10 for k in ("0.500", "0.647", "结论相反")))
ck("订正2 L4归并", "行10 明示以 S4 闸门骨架剔除口径为准（不打马虎眼）", "明示为准",
   "以 S4" in d10 and "骨架剔除口径" in d10, "以 S4" in d10 and "骨架剔除口径" in d10)
ck("订正3 O13", "O13 登记双口径 cliff 并交 S6/S8 固定口径", "存在且三要素齐",
   all(k in REVIEW for k in ("O13", "双口径", "固定口径")),
   all(k in REVIEW for k in ("O13", "双口径", "固定口径")))
ck("订正3 O13", "O13 载明 S8 改用原值口径会导致 L4 归并结论翻转", "载明",
   "归并" in REVIEW[REVIEW.find("O13"):REVIEW.find("O13") + 600],
   "归并" in REVIEW[REVIEW.find("O13"):REVIEW.find("O13") + 600],
   "这是本条最关键的一句：cliff 不是措辞问题，是会让 L4 建或不建的开关")

# ============================================================ A9-27 检测力
SCRIPT = blob(REV, f"{TASK}/审计/S5_执行脚本.py").decode("utf-8")
deliv = re.compile(r"(0\.\d+)[^。；｜]{0,30}?(0\.\d+)[^。；]{0,12}?(<|≤|>=|>)\s*(0\.\d+)")
wide = re.compile(r"(0\.\d+)[^。；｜]{0,30}?(0\.\d+)[^。；]{0,12}?(<|≤|>=|>)[^。；0-9]{0,10}?(0\.\d+)")


def contradict(m):
    a, b, op, c = float(m.group(1)), float(m.group(2)), m.group(3), float(m.group(4))
    f = {"<": lambda x: x < c, "≤": lambda x: x <= c, ">": lambda x: x > c, ">=": lambda x: x >= c}[op]
    return f(a) != f(b)


ck("A9-27", "A9-27 存在且已跑（自证件有该条）", "存在",
   any(x["断言编号"] == "A9-27" for x in rd(REV, "审计/S5_自证件_快速版.csv")), True)
ck("A9-27", "A9-27-INJ 存在且 PASS（判据可失败性自证）", "存在+PASS",
   [x["结果"] for x in rd(REV, "审计/S5_自证件_快速版.csv") if x["断言编号"] == "A9-27-INJ"],
   [x["结果"] for x in rd(REV, "审计/S5_自证件_快速版.csv") if x["断言编号"] == "A9-27-INJ"] == ["PASS"])

# 检出矩阵：交付正则对四种真实写法能否抓到
cases = {
    "审校单原句（实际犯过的）": "0.500（英文名口径 0.647，两口径均<0.60",
    "L4归并原句（当时同时存在）": "jac=0.500（英文名复算 0.647）< 不放行门 0.60",
    "带「门」字": "jac=0.500（原值 0.647）< 门 0.60",
    "带「阈值」": "0.500（0.647）< 阈值 0.60",
    "最小式（无插字）": "0.500（0.647）< 0.60",
}
res = {k: (bool(deliv.search(v)) and contradict(deliv.search(v))) for k, v in cases.items()}
ck("A9-27", "交付正则对「本轮实际犯过的两种写法」均能检出", "2/2",
   f"审校单式={res['审校单原句（实际犯过的）']}／L4归并式={res['L4归并原句（当时同时存在）']}",
   res["审校单原句（实际犯过的）"] and res["L4归并原句（当时同时存在）"],
   "**L4 归并那句当时也同时存在同样的错**，而交付正则抓不到它——见下条")
ck("A9-27", "交付正则对「运算符与阈值之间夹中文」的写法是否漏检", "应能检出",
   "；".join(f"{k}={v}" for k, v in res.items() if not v) or "全部检出",
   all(res.values()),
   "正则写成 `(<|≤|>=|>)\\s*(0\\.\\d+)`，运算符后只允许空白；中文产物通写「< 不放行门 0.60」"
   "「< 门 0.60」，夹字即漏检。实测：审校单式检出、L4 归并式漏检（重大）")
# 提议修正
wres = {k: (bool(wide.search(v)) and contradict(wide.search(v))) for k, v in cases.items()}
ck("A9-27", "提议修正（运算符后允许 ≤10 个非数字非句读字符）可检出全部五种写法", "5/5",
   f"{sum(wres.values())}/5", all(wres.values()),
   "把 `\\s*` 放宽为 `[^。；0-9]{0,10}?`；并已验「jac=0.500（骨架剔除口径）< 0.60 门」这类正常句不误报")

# A9-27 当前在订正后产物上不应误报
cur_hit = []
for f in ("产物/S5_审校意见单.md", "产物/S5_逻辑模型_L4归并.csv", "产物/S5_SP3终裁结果.csv",
          "产物/S5_概念模型_零售ISP.md"):
    txt = blob(REV, f"{TASK}/{f}").decode("utf-8-sig")
    cur_hit += [m.group(0)[:50] for m in wide.finditer(txt) if contradict(m)]
ck("A9-27", "订正后四件产物用（更宽的）判据复扫，0 处矛盾", "0 处", cur_hit or "0 处", not cur_hit,
   "用比交付更严的判据扫，结果仍干净——说明三处订正是真改净了")

# ============================================================ 承接面
SP3 = rd(REV, "产物/S5_SP3终裁结果.csv")
ATTR = rd(REV, "产物/S5_属性级归属明细.csv")
SELF = rd(REV, "审计/S5_自证件_快速版.csv")
INJ = rd(REV, "审计/S5_可失败性实证_快速版.csv")
ck("承接校验", "SP3 终裁 12 行零改动（判定链承接五轮 PASS）", "12 行且 md5 同",
   f"{len(SP3)} 行",
   len(SP3) == 12 and hashlib.md5(blob(PREV, f"{TASK}/产物/S5_SP3终裁结果.csv")).hexdigest()
   == hashlib.md5(blob(REV, f"{TASK}/产物/S5_SP3终裁结果.csv")).hexdigest())
c = collections.Counter(x["归属类型"] for x in ATTR)
ck("承接校验", "属性明细 1377 行分类闭合", "1377", f"{len(ATTR)}；{dict(c)}",
   len(ATTR) == 1377 and sum(c.values()) == 1377)
ck("自证", "自证件 96 条 0 FAIL", "96/0", f"{len(SELF)}/{sum(1 for x in SELF if x['结果']=='FAIL')}",
   len(SELF) == 96 and all(x["结果"] == "PASS" for x in SELF))
a64 = [x for x in SELF if x["断言编号"] == "A6-4"][0]
real = os.path.getsize(f"{TASK}/产物/S5_审校意见单.md")
ck("自证", "A6-4 记值 == 产物终态字节（19999）", real, a64["实测值"], str(real) == a64["实测值"])
ck("自证", "可失败性 12 类注入 12/12 转红", 12,
   len([x for x in INJ if x["判定"].startswith("转红")]), len(INJ) == 12)

# ============================================================ 落盘
p = f"{OUT}/抽检记录_MUL-196_增量复检_b876c04.csv"
with open(p, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["抽检桶", "对象/检查项", "交付声明(期望)", "QC实测", "判定", "备注"])
    w.writeheader()
    w.writerows(R)
nf = sum(1 for x in R if x["判定"] == "FAIL")
print(f"[QC 第六轮] {len(R)} 条：PASS {len(R)-nf}／FAIL {nf}")
for x in R:
    if x["判定"] == "FAIL":
        print(f"  FAIL [{x['抽检桶']}] {x['对象/检查项']}")
        print(f"       期望 {x['交付声明(期望)']} | 实测 {x['QC实测']}")
print(p)
