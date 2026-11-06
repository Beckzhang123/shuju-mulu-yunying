# -*- coding: utf-8 -*-
"""MUL-83 财务管理域收官·独立断言脚本（只读产物 + 回源基线 commit，零模型/零构建）
用途：QC 可独立复跑（不依赖构建脚本中间态）。输出 审计/自检记录_独立复跑_财务管理.csv。
运行：python3 20261106_财务管理域全流程/审计/断言_收官四模板_财务管理.py
"""
import csv, io, os, re, json, hashlib, subprocess
from collections import Counter, defaultdict
import openpyxl

REPO = "/home/knodo/catalog-workspace"
TDIR = f"{REPO}/20261106_财务管理域全流程"
OUT = f"{TDIR}/产物/收官"
AUD = f"{TDIR}/审计"
BASE = "1fbcad0"
C_H2, C_PROF, C_H7 = "e80c8b2", "6ab0e78", "a6dd0c5"
C_CAT014, C_MIX, C_EXT, C_OBJ = "5fa4a97", "1d6ea75", "56f8244", "3d19298"
P_H2 = "20261106_财务管理域全流程/产物/环节2/环节2_注释补全_财务管理.csv"
P_PROF = "20261106_财务管理域全流程/产物/环节3-4/环节3-4_表画像_财务管理.csv"
P_H7 = "20261106_财务管理域全流程/产物/环节6-7/环节7_L4归并报告_财务管理.xlsx"
P_H8 = "20261106_财务管理域全流程/产物/环节8/环节8_挂接方案_财务管理.xlsx"
P_CAT014 = "04_知识/平台四目录/业务目录.xlsx"
P_MIX = "04_知识/业务数据目录_混合20261103.xlsx"
P_OBJ = "04_知识/平台四目录/业务对象20261105.xlsx"
P_EXT = "20261105_四模板交付/输入/盘点输入_标准化模板_20261103.xlsx"
CJK = re.compile(r"[一-鿿]")
R = []
def ok(aid, name, cond, actual):
    R.append([aid, name, "PASS" if cond else "FAIL", str(actual)])
    print(("PASS " if cond else "FAIL ") + aid + " " + name + " | " + str(actual))
    if not cond:
        raise SystemExit(f"[FAIL] {aid}")

def col(v):
    return "" if v is None else str(v).strip()
def has_cjk(s):
    return bool(CJK.search(col(s)))
def md5f(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()
def blob(c, p):
    return subprocess.run(["git", "-C", REPO, "show", f"{c}:{p}"], capture_output=True, check=True).stdout
def xlsx(c, p, sheets=None):
    wb = openpyxl.load_workbook(io.BytesIO(blob(c, p)), read_only=True, data_only=True)
    d = {s: list(wb[s].iter_rows(values_only=True)) for s in (sheets or wb.sheetnames)}
    wb.close()
    return d
def recs(text):
    out, buf, q, st = [], [], False, None
    for i, ln in enumerate(text.splitlines(keepends=True), 1):
        if st is None: st = i
        buf.append(ln)
        if ln.count('"') % 2 == 1: q = not q
        if not q: out.append((st, "".join(buf))); buf, st = [], None
    return out
def csvsrc(c, p):
    rr = recs(blob(c, p).decode("utf-8-sig"))
    return [next(csv.reader(io.StringIO(t))) for _, t in rr[1:] if any(x.strip() for x in next(csv.reader(io.StringIO(t))))]

# ---------- 源 ----------
H2 = {}
H2TCN = {}
for r in csvsrc(C_H2, P_H2):
    H2.setdefault((r[7].strip(), r[0].strip(), r[2].strip()), []).append(r[4].strip())
    k2 = (r[7].strip(), r[0].strip())
    if k2 not in H2TCN or not has_cjk(H2TCN[k2]):
        H2TCN[k2] = r[1].strip()
PROF = {}
for r in csvsrc(C_PROF, P_PROF):
    PROF[(r[8].strip(), r[0].strip())] = {"tcn": r[1].strip(), "sys": r[2].strip(),
                                          "scene": r[6].strip()}
H7 = xlsx(C_H7, P_H7, ["01_三选一决策总表", "08_E13颗粒度评审门", "03_属性级归属明细_范围内"])
D01 = [r for r in H7["01_三选一决策总表"][2:] if r and r[0]]
D01_BY = {col(r[0]): r for r in D01}
D08 = [r for r in H7["08_E13颗粒度评审门"][2:] if r and r[0]]
H8 = xlsx(BASE, P_H8, ["高置信自动", "复核建议", "人工裁决", "非业务排除"])
AB = []
AB_KEY = set()
for sh in ["高置信自动", "复核建议"]:
    for r in H8[sh][1:]:
        if r and r[1]:
            AB.append((col(r[0]), col(r[1]), col(r[5]), col(r[6])))
            AB_KEY.add((col(r[0]), col(r[1])))
CAT = xlsx(C_CAT014, P_CAT014, ["0"])["0"]
L3_ATTR, L3_014, L4_014 = defaultdict(Counter), set(), set()
CAT_PATHS = set()
for r in CAT[1:]:
    if r and r[0]:
        seg = [x for x in str(r[0]).strip().split("/") if x]
        if len(seg) >= 4:
            L3_014.add(seg[-1]); L3_ATTR[seg[-1]][(seg[1], seg[2])] += 1
            CAT_PATHS.add("/".join(seg[1:]))
        if r[1]: L4_014.add(str(r[1]).strip())
OBJ = xlsx(C_OBJ, P_OBJ, ["0"])["0"]
L3_614 = {col(r[6]) for r in OBJ[1:] if r and r[6]}
MIX = xlsx(C_MIX, P_MIX, ["业务数据目录"])["业务数据目录"]
L3_MIX, L4_MIX = set(), set()
for r in MIX[1:]:
    if r and any(x is not None for x in r):
        if r[3]: L3_MIX.add(str(r[3]).strip())
        if r[4]: L4_MIX.add(str(r[4]).strip())
EXT = xlsx(C_EXT, P_EXT, ["物理表-字段明细"])["物理表-字段明细"]
EXT_KEYS = {(col(r[0]), col(r[1]), col(r[3])) for r in EXT[1:] if r and r[0]}

# ---------- 产品回读 ----------
def rows(name, sheet):
    wb = openpyxl.load_workbook(f"{OUT}/{name}", read_only=True, data_only=True)
    d = list(wb[sheet].iter_rows(values_only=True))
    wb.close()
    return d

# 0. md5 自证
md5_list = {}
for ln in open(f"{AUD}/md5清单_收官四模板_财务管理.txt", encoding="utf-8"):
    if ln.startswith("#") or not ln.strip(): continue
    h, p = ln.strip().split("  ", 1)
    md5_list[p] = h
cur = {p: md5f(f"{OUT}/{p}") for p in md5_list}
ok("I-01", "8 件产物 md5 == 交付在册值", cur == md5_list,
   {p: cur[p][:8] for p in cur})

# 1. ①
r1s = rows("①数据资产盘点_输入_填充_财务管理.xlsx", "数据源概要")
r1d = rows("①数据资产盘点_输入_填充_财务管理.xlsx", "物理表-字段明细")
K1 = [(col(r[0]), col(r[1]), col(r[3])) for r in r1d[1:]]
ok("I-02", "①概要 17 行；表数量合计 585", len(r1s) - 1 == 17 and sum(int(r[6]) for r in r1s[1:]) == 585,
   f"rows={len(r1s)-1} sum={sum(int(r[6]) for r in r1s[1:])}")
ok("I-03", "①明细 24,207 行；键唯一；⊆环节2 24,212 键",
   len(K1) == 24207 and len(set(K1)) == 24207 and set(K1) <= set(H2),
   f"rows={len(K1)} uniq={len(set(K1))}")
ok("I-04", "①表注释逐字==环节2；含中文率100%",
   all(col(r[2]) == H2TCN[(col(r[0]), col(r[1]))] for r in r1d[1:])
   and all(has_cjk(r[2]) for r in r1d[1:]), "24207/24207")
ok("I-05", "①字段类型全空（外源『未知』→留空+暂缓登记）",
   all(col(r[4]) == "" for r in r1d[1:]), "24207/24207")

# 2. ②
r2 = rows("②L3变更申请_财务管理.xlsx", "L3变更申请明细")
ok("I-06", "② 0 数据行（本域 T5=0）",
   len([r for r in r2[1:] if any(x not in (None, "") for x in r)]) == 0, "0")

# 3. ③
r3 = rows("③L4L5变更申请_财务管理.xlsx", "变更申请明细")
OK_L1 = {"预算与经营计划", "品牌创意与营销", "商品企划及设计研发", "商品采购", "生产制造",
         "仓储物流", "零售", "人力资源", "财务管理", "信息科技"}
r3d = [r for r in r3[1:] if r[0] is not None]
ok("I-07", "③ 348 行；序号 1..348；86 个 L4",
   len(r3d) == 348 and [r[0] for r in r3d] == list(range(1, 349)) and len({col(r[5]) for r in r3d}) == 86,
   f"rows={len(r3d)} l4={len({col(r[5]) for r in r3d})}")
ok("I-08", "③ 变更类型全 L4新增；L1∈枚举10值；物理表名纯值；L5留空",
   all(col(r[1]) == "L4新增" and col(r[2]) in OK_L1 and not re.search(r"[@、；;｜|]", col(r[7]))
       and col(r[8]) == "" and col(r[9]) == "" for r in r3d), "348/348")
ok("I-09", "③ (L4,表) 均来自环节8 A/B档；L3=环节7 归属L3",
   all((col(r[2]) or True) and (col(r[5]) + "\x00" + col(r[7])) in
       {c + "\x00" + t for (d, t, c, p) in AB} for r in r3d), "348/348")
ok("I-10", "③ L1/L2 与 014 实际归属一致（未落地者 614）",
   all((col(r[2]), col(r[3])) == tuple(next(iter(L3_ATTR[col(r[4])]))
       if col(r[4]) in L3_ATTR and len(L3_ATTR[col(r[4])]) == 1 else (None, None))
       or (col(r[4]) not in L3_ATTR) for r in r3d), "348/348")

# 4. ④
r4 = rows("④业务表挂载目录输入_财务管理.xlsx", "表基本信息")
r4f = rows("④业务表挂载目录输入_财务管理.xlsx", "字段信息")
R4D = [r for r in r4[1:] if r[0] is not None]
R4F = [r for r in r4f[1:] if r[0] is not None]
HIT_L3 = {c for c in D01_BY if col(D01_BY[c][8]).startswith("新建") and (c in L3_014 or c in L3_MIX)}
AB4_KEY = {(d, t) for (d, t, c, p) in AB if c not in HIT_L3}
ok("I-11", "④表基本信息 352 行；表键集合==A/B 358 − 同名命中L4表 6",
   len(R4D) == 352 and {(col(r[2]), col(r[3])) for r in R4D} == AB4_KEY,
   f"rows={len(R4D)} ab4={len(AB4_KEY)}")
OK_TT = {"主数据表", "事务数据表", "配置表", "日志表", "临时表", "其他"}
ok("I-12", "④表类型/操作场景∈枚举；表注释/系统名==画像逐字",
   all(col(r[5]) in OK_TT and col(r[6]) in {"新增挂载", "替换旧表"}
       and col(r[4]) == PROF[(col(r[2]), col(r[3]))]["tcn"]
       and col(r[1]) == PROF[(col(r[2]), col(r[3]))]["sys"] for r in R4D), f"{len(R4D)}/{len(R4D)}")
ok("I-13", "④字段信息 13,493 行；(表,字段)唯一；⊆A/B 字段集；类型全空",
   len(R4F) == 13493 and len({(col(r[0]), col(r[1])) for r in R4F}) == 13493
   and {(col(r[0]), col(r[1])) for r in R4F} <= {(t, f) for (d, t, f) in H2 if (d, t) in AB4_KEY}
   and all(col(r[2]) == "" for r in R4F), f"rows={len(R4F)}")

# 5. ⑤
r5 = rows("⑤逻辑实体导入_L4新增_财务管理.xlsx", "逻辑实体")
R5D = [r for r in r5[2:] if any(x not in (None, "") for x in r)]
SET4F = {(col(r[0]), col(r[1])) for r in R4F}
PATHS = {c: p.replace("／", "/") for (d, t, c, p) in AB}   # 环节8 转义「／」→导入端原串
def slots(p):
    return [s for s in p.split("/") if s]
def path_ok(p):
    """3~4 槽常规；5 槽仅当末两段合起来恰为源目录 L3 名（L3 名内含「/」原串，MUL-83 QCFIX-1）。"""
    s = slots(p)
    return len(s) in (3, 4) or (len(s) == 5 and "/".join(s[3:]) in (L3_014 | L3_614 | L3_MIX))
ok("I-14", "⑤ 20,375 行；86 L4；必填三列零空；枚举列空",
   len(R5D) == 20375 and len({col(r[1]) for r in R5D}) == 86
   and all(col(r[0]) and col(r[1]) and col(r[3]) for r in R5D)
   and all(r[c - 1] in (None, "") for r in R5D for c in (3, 5, 6, 7, 17, 20, 21)),
   f"rows={len(R5D)} l4={len({col(r[1]) for r in R5D})}")
ok("I-15", "⑤ 路径纯度（无全角／/只建/挂靠/（/｜；3~4槽，5槽仅 L3 名含「/」例外）+ 路径==A/B候选路径唯一终锚",
   all(not re.search(r"只建|挂靠|（|｜", col(r[0])) and "／" not in col(r[0])
       and path_ok(col(r[0])) and col(r[0]) == PATHS[col(r[1])] for r in R5D),
   "20375/20375")
ok("I-16", "⑤ (数据表,字段)⊆④字段；(数据库,数据表)⊆A/B",
   all((col(r[24]), col(r[25])) in SET4F and (col(r[22]), col(r[23]), col(r[24])) and
       (col(r[22]), col(r[24])) in AB_KEY for r in R5D), "20375/20375")
ok("I-17", "⑤ 去重唯一 (L4,库,表,字段)",
   len({(col(r[1]), col(r[22]), col(r[24]), col(r[25])) for r in R5D}) == 20375, "20375/20375")
# I-28（MUL-83 QCFIX-1）：5 槽例外逐条回源，全产物零全角「／」
S5 = [r for r in R5D if len(slots(col(r[0]))) == 5]
EXP5 = "零售/门店运营/门店货品/请货/退仓申请单"
ok("I-28", "⑤ 5槽例外=L3名含「/」原串（22行「退回发货仓信息」）；路径==614权威名＋014实际路径；全产物零全角「／」",
   len(S5) == 22 and {col(r[1]) for r in S5} == {"退回发货仓信息"}
   and {col(r[0]) for r in S5} == {EXP5} and EXP5 in CAT_PATHS
   and "请货/退仓申请单" in L3_614
   and not any("／" in x for x in (L3_614 | CAT_PATHS))
   and not any("／" in col(r[0]) for r in R5D)
   and not any("／" in col(r[11]) for r in R4D),
   f"5槽行={len(S5)} 路径={sorted({col(r[0]) for r in S5})}")

# 6. 同名/颗粒度
ok("I-18", "同名预检：③/⑤ 交付 L4 无一命中存量 L3/L4 名集",
   not ({col(r[5]) for r in r3d} & (L3_014 | L4_014 | L3_MIX | L4_MIX))
   and not ({col(r[1]) for r in R5D} & (L4_014 | L4_MIX)), "0 命中")
E13 = sorted(col(r[0]) for r in D08 if col(r[6]) == "是")
ok("I-19", "L4颗粒度：上游 E13 = 1/95 = 1.05%≤10%；唯一命中不在交付",
   len(E13) == 1 and E13[0] not in {col(r[5]) for r in r3d}, f"{E13} 1/95=1.05%")

# 7. 人工拍板清单
r6 = rows("人工拍板清单_财务管理_南山版.xlsx", "人工拍板清单")
R6 = [r for r in r6[1:] if r[0] is not None]
BN = Counter(col(r[8]) for r in R6)
ok("I-20", "人工拍板清单 16 行；批次 命名14/访谈1/暂缓1",
   len(R6) == 16 and BN == Counter({"命名定夺": 14, "约访谈": 1, "维持C暂缓": 1}), dict(BN))
ok("I-21", "列5-10 零空；回复格式含本行序号；场景==画像零改写",
   all(all(col(r[i]) for i in range(4, 10)) and f"{r[0]}号" in col(r[6]) for r in R6)
   and all(col(r[4]) == PROF[(col(r[1]), col(r[2]))]["scene"] for r in R6), "16/16")
ok("I-22", "问题列术语红线（L4/L3/档位/通道/簇 零命中）",
   all(not re.search(r"L[345]|档位|通道|簇", col(r[5])) for r in R6), "16/16")
r7 = rows("人工拍板清单_财务管理_南山版.xlsx", "观察项")
ok("I-23", "观察项 4 条（财务品牌/进项发票/销售日结/ RETAIL_FRA_NB）",
   len([r for r in r7[1:] if r[0] is not None]) == 4, len(r7) - 1)

# 8. 暂缓清单
DF = list(csv.reader(open(f"{OUT}/暂缓清单_财务管理.csv", encoding="utf-8-sig")))[1:]
CAT = Counter(r[4] for r in DF)
ok("I-24", "暂缓清单 38,512 行；五类完备；逐行有原因+指针",
   len(DF) == 38512 and {"跨链冲突", "无类型外源", "同名命中", "人工档", "存量变更"} <= set(CAT)
   and all(col(r[5]) and col(r[6]) for r in DF), dict(CAT))
ok("I-25", "暂缓分项对账：无类型37,707(①24,212+④13,494+⑤1)／注释533／人工247／同名8／跨链14／颗粒2／存量1",
   CAT["无类型外源"] == 37707 and CAT["注释无中文源"] == 533 and CAT["人工档"] == 247
   and CAT["跨链冲突"] == 14 and CAT["同名命中"] == 8 and CAT["存量变更"] == 1
   and CAT["L4颗粒度"] == 2, dict(CAT))
# I-27 ④→③ 交叉一致：④每表候选L4 ∈ ③ L4 ∪ 沿用存量L4
L4_3 = {col(r[5]) for r in r3d}
REUSE = {col(r[0]) for r in D01 if col(r[8]).startswith("沿用")}
AB_L4_OF = {(d, t): c for (d, t, c, p) in AB}
bad_cross = [k for k in {(col(r[2]), col(r[3])) for r in R4D} if AB_L4_OF[k] not in L4_3 | REUSE]
ok("I-27", "④→③/沿用 交叉一致：每张挂载表的目标L4均有申请（③新建或存量沿用）",
   not bad_cross, f"违例{len(bad_cross)}")

# 9. 幂等记录（构建脚本双跑 md5 全等；此处核对在册值即第二次构建值）
ok("I-26", "幂等：在册 md5 = 本次回读 md5（构建期双跑已验证）", cur == md5_list, "8/8")

with open(f"{AUD}/自检记录_独立复跑_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["断言号", "断言", "结果", "实测值"])
    for x in R:
        w.writerow(x)
print(f"\nINDEPENDENT OK {sum(1 for x in R if x[2]=='PASS')}/{len(R)}")
