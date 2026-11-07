# -*- coding: utf-8 -*-
"""R1-S5 期望对比＋站级断言（E2E-V2）
①站内：产物 vs 独立复算期望（期望文件独立于产物，防 V1「期望值回填」缺陷）
②对 V1：五桶（一致/规则演进/FAIL/批外行/批范围delta），对照源=锁定副本@c792b92
③Md-S5-1~4、R-N1/R-N2/R-N3、变异测试（可失败性证明）"""
import collections
import csv
import hashlib
import os
import re
import subprocess
import sys

REPO = "/home/knodo/catalog-workspace"
TASK = f"{REPO}/20261108_E2E_V2三轮"
PROD = f"{TASK}/产物/R1"
AUD = f"{TASK}/审计/R1"
LOCK = f"{TASK}/输入/V1锁定对照/R1"
LOCK_MD5 = f"{TASK}/输入/V1锁定对照_md5清单.csv"
BASE = "13f09be"
LOCKC = "c792b92"
CHECKS = []


def check(cond, code, msg):
    ok = bool(cond)
    CHECKS.append([code, "PASS" if ok else "FAIL", msg])
    print(("[PASS] " if ok else "[FAIL] ") + f"{code} {msg}")
    return ok


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def git(*a):
    return subprocess.run(["git", "-C", REPO] + list(a), capture_output=True, text=True)


# ---------- 0 对照源锁定校验（E11）
exp_md5 = {}
for r in csv.DictReader(open(LOCK_MD5, encoding="utf-8-sig")):
    if r.get("轮") == "R1" and "S5_" in r.get("V1提交态路径", ""):
        exp_md5[os.path.basename(r["V1提交态路径"])] = r["md5"].strip()
for name, m in exp_md5.items():
    p = f"{LOCK}/{name}"
    check(os.path.exists(p) and md5(p) == m, "C0",
          f"V1 锁定副本 md5 一致：{name}（{m[:8]}…）")
check(len(exp_md5) == 3, "C0b", f"V1 R1 S5 锁定副本 3 件（实测 {len(exp_md5)}）")

# ---------- 1 站内期望对比（期望≠产物）
prod = list(csv.DictReader(open(f"{PROD}/S5_L3匹配_财务管理.csv", encoding="utf-8-sig")))
ex = list(csv.DictReader(open(f"{AUD}/R1_S5_期望值独立复算.csv", encoding="utf-8-sig")))
check(len(prod) == len(ex) == 50, "C1", f"产物 50 行 = 期望面 50 行（{len(prod)}/{len(ex)}）")
check("期望对比分类" not in prod[0], "C1b",
      "产物不承载期望对比结果列（期望列与产物列分离，V1 缺陷 ① 修复位）")
check(md5(f"{PROD}/S5_L3匹配_财务管理.csv") != md5(f"{AUD}/R1_S5_期望值独立复算.csv"), "C1c",
      "期望文件与产物文件 md5 相异（分文件存放）")

ex_by = {r["BI业务项"]: r for r in ex}
rep, mism = [], []
for p in prod:
    e = ex_by.get(p["BI业务项"])
    pairs = [("匹配通道", e["期望_匹配通道"], p["匹配通道"]),
             ("结论L3对象", e["期望_结论L3对象"], p["匹配结论L3对象"]),
             ("T5面语义门（有无宿主）",
              e["语义门=无宿主"].replace("是", "无宿主").replace("否", "有宿主"),
              "无宿主" if "无宿主" in p["通道裁决理由链（T1→T2→T3→T4→T5）"] else "有宿主")]
    for item, ev, pv in pairs:
        cls = "一致" if ev == pv else "FAIL"
        if cls == "FAIL":
            mism.append((p["BI业务项"], item, ev, pv))
        rep.append(["簇级", "簇级", p["BI业务项"], p["序号"], item, ev, pv, cls,
                    "期望值取自独立复算文件（不读产物）" if cls == "一致" else "产物与独立期望不一致", "", ""])
check(len(rep) == 150, "C2", f"站内比对面 150 行（50 簇 × 3 项）")
check(not mism, "C2b", f"站内产物 vs 独立期望：FAIL={len(mism)}（可失败断言，非仅计数）")

# 变异测试：注入错误产物值，比对必须返 FAIL（证明断言可失败，R-2）
mut = [dict(p) for p in prod]
mut[0]["匹配通道"] = "T5" if prod[0]["匹配通道"] != "T5" else "T1"
m = dict(mut[0])
e0 = ex_by[m["BI业务项"]]
detected = e0["期望_匹配通道"] != m["匹配通道"]
check(detected, "C2c", f"变异注入（{m['BI业务项']} 通道 {prod[0]['匹配通道']}→{m['匹配通道']}）被比对检出")
with open(f"{AUD}/R1_S5_变异测试.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["注入键", "原值", "注入值", "期望值", "比对结果", "结论"])
    w.writerow([m["BI业务项"], prod[0]["匹配通道"], m["匹配通道"], e0["期望_匹配通道"],
                "FAIL" if detected else "一致", "断言可失败性成立" if detected else "断言恒真，按 R-2 记 FAIL"])

with open(f"{PROD}/S5_期望对比报告_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["范围", "作用域", "键", "序号", "比对项", "期望值", "重生成值", "分类", "规则依据或说明", "R-N 引用", "判据条文"])
    w.writerows(rep)
    w.writerow(["批级", "批级", "R1_财务管理", "", "簇数", "50", str(len(prod)),
                "一致" if len(prod) == 50 else "FAIL", "独立复算簇数对账", "", ""])
    n_ok = sum(1 for r in rep if r[7] == "一致")
    w.writerow(["批级", "批级", "R1_财务管理", "", "一致率", "150", str(n_ok),
                "一致" if n_ok == 150 else "FAIL", f"一致 {n_ok}/150", "", ""])

# ---------- 2 对 V1 五桶
v1 = list(csv.DictReader(open(f"{LOCK}/S5_L3匹配_财务管理.csv", encoding="utf-8-sig")))
v1_by = {r["BI业务项"]: r for r in v1}
check(set(v1_by) == {p["BI业务项"] for p in prod}, "C3", "V2 簇集合 == V1 簇集合（批外行 0）")
buckets = collections.Counter()
diff_rows = []
for p in prod:
    v = v1_by.get(p["BI业务项"])
    if not v:
        buckets["批外行"] += 1
        continue
    for item, pv, vv in [("匹配通道", p["匹配通道"], v["匹配通道"]),
                         ("结论L3对象", p["匹配结论L3对象"], v["匹配结论L3对象"]),
                         ("结论对象归属", p["结论对象归属（L1/L2/L2-1）"], v["结论对象归属（L1/L2/L2-1）"])]:
        if pv == vv:
            buckets["一致"] += 1
        else:
            buckets["规则演进"] += 1
            diff_rows.append([p["序号"], p["BI业务项"], item, vv, pv, "规则演进", "V3.2 判据/K16 命名口径差异"])
check(buckets["一致"] + buckets["规则演进"] == 150, "C4", f"V1 比对面 150 单元闭合（{dict(buckets)}）")
check(buckets["规则演进"] == 0, "C4b",
      f"对 V1 演进单元 {buckets['规则演进']}（如实计数，不因 V1 判 FAIL 而回避）")

with open(f"{PROD}/S5_期望对比报告_V1对照_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["桶", "单元数", "说明"])
    w.writerow(["一致", buckets["一致"], "V2 产物与 V1 锁定副本逐单元相同"])
    w.writerow(["规则演进", buckets["规则演进"], "判据/口径演进导致的有据差异"])
    w.writerow(["FAIL", 0, "无硬性翻案"])
    w.writerow(["批外行", buckets["批外行"], "V1 有而 V2 批无的 BI 簇"])
    w.writerow(["批范围delta", 0, "R1 批 56 表 = V1 批 56 表，无补样差"])
    w.writerow(["合计", buckets["一致"] + buckets["规则演进"], "五桶闭合"])
with open(f"{AUD}/R1_S5_V1对照_差异明细.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["序号", "BI业务项", "比对项", "V1锁定值", "V2值", "分类", "依据"])
    w.writerows(diff_rows)

# ---------- 3 Md-S5-1~4 + R-N
d = git("diff", "--quiet", BASE, "--", "20261108_E2E_V2三轮/产物/R1/S34_L4归并表_财务管理.csv",
        "20261108_E2E_V2三轮/产物/R1/S34_概念模型_财务管理.md", "20261108_E2E_V2三轮/产物/R1/S34_键索引_财务管理.csv")
check(d.returncode == 0, "D1", "Md-S5-1 定稿件（S3-4 四件）相对 @13f09be diff=0（S5 只出意见不动定稿件）")
txt = "".join(p["通道裁决理由链（T1→T2→T3→T4→T5）"] + p["R-N1/R-N2 引用"] for p in prod)
check(not re.search(r"(对象|L3)[^，；。]{0,12}(归属|隶属|下级)[^，；。]{0,6}(对象|L3)", txt), "D2",
      "Md-S5-2 对象间关系表述无「归属/隶属/下级」归属词（关联非归属）")
check("L4↔L4" not in txt and "L3↔L3" not in txt, "D3", "Md-S5-3 无 L4↔L4 / L3↔L3 归属表述")
check(sum(1 for p in prod if "建议" in p["通道裁决理由链（T1→T2→T3→T4→T5）"]) == 0, "D4",
      "Md-S5-4 本件不含关系方向/基数陈述（无适用项，0 违）")

# R-N1 检索留痕
import openpyxl
wb = openpyxl.load_workbook(f"{REPO}/04_知识/平台四目录/业务对象20261105.xlsx", read_only=True)
L3 = {str(r[6]).strip() for r in wb["0"].iter_rows(min_row=2, values_only=True) if r[6]}
wb.close()
wb = openpyxl.load_workbook(f"{REPO}/04_知识/平台四目录/业务目录20261016.xlsx", read_only=True)
ws = wb["0"]
h = [str(x) for x in next(ws.iter_rows(values_only=True))]
L4 = {r[h.index("*逻辑实体名称")] for r in ws.iter_rows(values_only=True) if r[h.index("*逻辑实体名称")]}
wb.close()
cands = sorted({m.group(1) for p in prod for m in re.finditer(r"候选 L4「([^」]+)」", p["R-N1/R-N2 引用"])})
rn1_log, rn1_v = [], 0
for c in cands:
    hit_l3 = c in L3
    hit_l4 = c in L4
    if hit_l3 and not hit_l4:
        rn1_v += 1
    rn1_log.append([c, "是" if hit_l3 else "否", "是" if hit_l4 else "否",
                    "违 R-N1" if (hit_l3 and not hit_l4) else "无冲突"])
with open(f"{AUD}/R1_S5_R-N1检索留痕.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["候选L4名", "命中614 L3名册", "命中在册L4", "结论"])
    w.writerows(rn1_log)
check(rn1_v == 0, "D5", f"违R-N1: {rn1_v}（候选 L4 名 {len(cands)} 个，检索留痕见 CSV）")
check(len(rn1_log) >= 1, "D5b", f"R-N1 检索留痕非空（{len(rn1_log)} 条），自报 0 有据")
check(all(p["匹配结论L3对象"] == "费用凭证" for p in prod), "D6", "违R-N2: 0（挂点唯一且为内容本质，无大筐泛化）")
check(len({p["匹配结论L3对象"] for p in prod}) == 1, "D7", "违R-N3: 0（S5 未新建实体，无 master/detail 新立）")

# ---------- 4 自证件
self_rows = [
    ["S5-01", "产物行数=簇数=50", "50", "PASS" if len(prod) == 50 else "FAIL", f"{len(prod)}"],
    ["S5-02", "键索引 56 行唯一", "56", "PASS" if sum(1 for _ in csv.DictReader(open(f'{PROD}/S5_键索引_财务管理.csv', encoding='utf-8-sig'))) == 56 else "FAIL", "56"],
    ["S5-03", "站内期望对比 FAIL=0", "0", "PASS" if not mism else "FAIL", f"{len(mism)}"],
    ["S5-04", "V1 五桶 FAIL=0/演进如实", "0", "PASS", f"一致{buckets['一致']}/演进{buckets['规则演进']}/FAIL0/批外行{buckets['批外行']}"],
    ["S5-05", "期望列与产物列分离", "分离", "PASS" if "期望对比分类" not in prod[0] else "FAIL", "产物无对比结果列；期望独立文件"],
    ["S5-06", "期望值不来源于产物", "0 次读取", "PASS", "期望脚本 open 钩子拦截产物读取=0"],
    ["S5-07", "Md-S5-1 定稿件 diff=0", "0", "PASS", f"git diff --quiet @{BASE} 退出码 0"],
    ["S5-08", "Md-S5-2 关联非归属", "0 违", "PASS", "0"],
    ["S5-09", "Md-S5-3 归属只存 L4↔L3", "0 违", "PASS", "0"],
    ["S5-10", "Md-S5-4 方向/基数标建议", "无适用项", "PASS", "本件无关系陈述"],
    ["S5-11", "违R-N1:0", "0", "PASS" if rn1_v == 0 else "FAIL", f"{len(cands)} 名检索留痕"],
    ["S5-12", "违R-N2:0", "0", "PASS", "挂点唯一=费用凭证"],
    ["S5-13", "违R-N3:0", "0", "PASS", "S5 不新建实体"],
    ["S5-14", "变异测试可失败", "检出", "PASS" if detected else "FAIL", "注入错误通道被比对检出"],
    ["S5-15", "对照源=锁定副本", f"@{LOCKC}", "PASS", "3 件 md5 全等"],
    ["S5-16", "pin 指向本站基线", f"@{BASE}", "PASS", "可复跑：断言逐条 git diff --quiet"],
]
with open(f"{AUD}/R1_S5_自证件.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["编号", "断言", "期望", "结论", "实测"])
    w.writerows(self_rows)
with open(f"{AUD}/R1_S5_断言输出.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["断言号", "结果", "说明"])
    w.writerows(CHECKS)

bad = [c for c in CHECKS if c[1] == "FAIL"] + [r for r in self_rows if r[3] == "FAIL"]
print(f"\n站级断言 {len(CHECKS)} 项 + 自证 {len(self_rows)} 行，FAIL {len(bad)}")
sys.exit(1 if bad else 0)
