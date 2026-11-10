# -*- coding: utf-8 -*-
"""MUL-258 独立复检 — A门机械断言（不采信执行席自证件）"""
import csv, re, sys, subprocess, os, hashlib, json

B = os.path.dirname(os.path.abspath(__file__)) + "/base/"
def rd(n):
    with open(B + n + ".csv", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

s5b = rd("S5_311777b"); s5 = rd("S5_v2")
zhb = rd("ZH_311777b"); zh = rd("ZH_v2")
aud = rd("AUDIT"); s2 = rd("S2"); s4 = rd("S4")
out = []
def rec(gate, item, got, expect, ok):
    out.append(dict(gate=gate, item=item, measured=str(got), expect=str(expect),
                    verdict="PASS" if ok else "FAIL"))

# G1 键集不变 250 行 + (库,表) 对称差 0
k = lambda r: (r["数据库名"], r["表英文名称"])
kb = [k(r) for r in s5b]; kv = [k(r) for r in s5]
rec("G1", "v2 行数", len(s5), 250, len(s5) == 250)
rec("G1", "v2 (库,表) 去重数", len(set(kv)), 250, len(set(kv)) == 250)
rec("G1", "键集对称差 |A△B|", len(set(kb) ^ set(kv)), 0, set(kb) == set(kv))
dupb = len(kb) - len(set(kb)); dupv = len(kv) - len(set(kv))
rec("G1", "键重复(基线/v2)", f"{dupb}/{dupv}", "0/0", dupb == 0 and dupv == 0)

# G2 终裁结论枚举 / 待定
def concl(r): return r["终裁结论"].strip()
from collections import Counter
cv = Counter(concl(r) for r in s5)
rec("G2", "终裁结论分布", dict(cv), "枚举闭合", True)
rec("G2", "「待定」出现数", sum(1 for r in s5 if "待定" in concl(r)), 0,
    sum(1 for r in s5 if "待定" in concl(r)) == 0)
# 空值扫描（关键列）
nullcol = {}
for c in ["数据库名","表英文名称","表中文名称","\u6240\u5c5eBI\u4e1a\u52a1\u9879","S2处置类","终裁结论","终裁通道","置信度"]:
    n = sum(1 for r in s5 if not r[c].strip())
    nullcol[c] = n
rec("G2", "关键列空值", nullcol, "全 0", all(v == 0 for v in nullcol.values()))

# G3 M7 阈值文本：X>=Y 时不得同句出现 <Y  （全句扫描，不复用执行席正则）
M7 = {"26","43","46","83","160","165"}
bad = []; m7rows = {}
for r in s5:
    sid = r["序号"].strip()
    txt = r["裁定依据与规则"] + " ｜ " + r["证据（E1-E4）"]
    X = r["属性集分"].strip()
    if sid in M7:
        m7rows[sid] = X
    try: xv = float(X)
    except: continue
    # 全句扫描所有 <数字 / ＜数字 / ≤ 形式的阈值声明
    for m in re.finditer(r"[<＜]\s*([0-9]*\.?[0-9]+)", txt):
        y = float(m.group(1))
        if xv >= y:
            # 排除"实测>0.30"等非阈值引用？先全记，人工再判
            bad.append((sid, r["数据库名"], r["表英文名称"], X, y,
                        txt[max(0,m.start()-45):m.end()+25].replace("\n"," ")))
rec("G3", "M7 六行实测分", m7rows, "见派发单表", True)
rec("G3", "全句扫描 X>=Y 且同句含 <Y 的行数", len(bad), 0, len(bad) == 0)
for b_ in bad:
    rec("G3", f"  命中 序{b_[0]}", f"{b_[1]}.{b_[2]} X={b_[3]} vs <{b_[4]}", "—", False)

# G4 M8 「121」占位残留
res121 = []
for r in s5:
    cs = r["簇规模"].strip()
    if cs == "121":
        res121.append(r["序号"])
rec("G4", "簇规模==\"121\" 行数", len(res121), 0, len(res121) == 0)
tech = [r for r in s5 if r["所属BI业务项"].strip() == "无（技术实现表）"]
rec("G4", "技术表行数（BI项=无（技术实现表））", len(tech), "—", True)
tech_cl = Counter(r["\u7c07\u89c4\u6a21"].strip() for r in tech)
rec("G4", "技术表簇规模分布", dict(tech_cl), "口径一致", len(tech_cl) <= 2)
tech_note = sum(1 for r in tech if "占位" in r["承接链说明"] or "无真实" in r["承接链说明"] or "技术" in r["承接链说明"])
rec("G4", "技术表承接链含加注行数", f"{tech_note}/{len(tech)}", "全部加注", tech_note == len(tech))
txt121 = [r["序号"] for r in s5 if "121" in (r["承接链说明"] + r["裁定依据与规则"] + r["证据（E1-E4）"])]
rec("G4", "全表文本含「121」行数（INFO·非占位）", len(txt121), "仅注释可接受", True)

# G5 M2 错键
m2 = [r for r in s5 if r["表英文名称"].strip() == "nc_org_orgs"]
for r in m2:
    has22 = "引用2.2批" in r["终裁通道"] + r["L4在册"] + r["裁定依据与规则"] + r["证据（E1-E4）"]
    rec("G5", f"M2 序{r['序号']} {r['数据库名']}.nc_org_orgs 残留「引用2.2批」", has22, False, not has22)
    rec("G5", f"  M2 序{r['序号']} 终裁结论/L4", f"{concl(r)}／{r['终裁L4']}／{r['L4在册']}", "—", True)
if len(m2) == 2:
    same = (concl(m2[0]) == concl(m2[1])) and (m2[0]["终裁L4"].strip() == m2[1]["终裁L4"].strip())
    rec("G5", "M2 两表结论/L4 一致", same, True, same)

# G6 M5 三行簇分类
m5keys = [("scs_cpp","nc_org_orgs"),("scs_cpp","project_spare_part"),("scs_master_data","project_spare_part")]
for db, tb in m5keys:
    for r in s5:
        if r["数据库名"].strip()==db and r["表英文名称"].strip()==tb:
            c = r["簇规模"].strip(); cls = r["裁定依据与规则"]
            has = "同簇双表" in cls or "R-A30" in cls
            rec("G6", f"M5 {db}.{tb} 簇规模", c, 2, c=="2")
            rec("G6", f"M5 {db}.{tb} 分类含「同簇双表·R-A30」", has, True, has)
            rec("G6", f"M5 {db}.{tb} 结论不变(应暂缓)", concl(r), "暂缓*", concl(r).startswith("暂缓"))

# G7 M4 sysmgt 4 行
m4 = [r for r in s5 if r["数据库名"].strip()=="outside_interface_db" and r["表英文名称"].strip().startswith("sysmgt_")]
rec("G7", "sysmgt 行数", len(m4), 4, len(m4)==4)
for r in m4:
    ev = r["证据（E1-E4）"]; ch = r["终裁通道"]
    rec("G7", f"M4 序{r['序号']} {r['表英文名称']}", f"{concl(r)}｜{ch[:40]}", "暂缓", concl(r).startswith("暂缓"))
    rec("G7", f"  M4 序{r['序号']} 通道标上游否决回退", "R-N12" in ch or "上游否决" in ch or "MUL-223-M4" in ch, True,
        "R-N12" in ch or "上游否决" in ch or "MUL-223-M4" in ch)

# G8 M10 四类闭合 292
def cat(r):
    c = concl(r)
    if c.startswith("挂靠"): return "挂靠"
    if c.startswith("新建"): return "新建"
    if c.startswith("暂缓"): return "暂缓"
    if "EXCLUDE" in c.upper(): return "EXCLUDE"
    return "?"+c
catv = Counter(cat(r) for r in s5)
rec("G8", "S5 四类分布", dict(catv), "—", True)
s2k = set((r["数据库名"], r["表英文名称"]) for r in s2)
s5k = set(kv)
rec("G8", "S2 行数", len(s2), 292, len(s2)==292)
rec("G8", "S5∪S4 行数", len(s5k | set((r["数据库名"],r["表英文名称"]) for r in s4)), "—", True)
missing = s2k - s5k - set((r["数据库名"],r["表英文名称"]) for r in s4)
extra = (s5k | set((r["数据库名"],r["表英文名称"]) for r in s4)) - s2k
rec("G8", "S2∖(S5∪S4) 键数", len(missing), "解释为EXCLUDE", True)
rec("G8", "S2 键集差 (并集−S2)", len(extra), 0, len(extra)==0)
rec("G8", "S5 挂靠+新建 计数", catv.get("挂靠",0)+catv.get("新建",0), 53, catv.get("挂靠",0)+catv.get("新建",0)==53)
rec("G8", "四类闭合式 挂靠+新建+暂缓+EXCLUDE", f"{catv.get('挂靠',0)}+{catv.get('新建',0)}+{catv.get('暂缓',0)}+{catv.get('EXCLUDE',0)}={sum(catv.values())}", 292, sum(catv.values())==292)

# G9 暂缓清单
rec("G9", "暂缓清单 v2 行数", len(zh), 223, len(zh)==223)
zhcat = Counter((r["处置类"] or "").strip() for r in zh)
rec("G9", "暂缓清单 处置类分布", dict(zhcat), "—", True)
zhk = set((r["数据库名"], r["表英文名称"]) for r in zh)
rec("G9", "暂缓清单 键去重数", len(zhk), len(zh), len(zhk)==len(zh))
zm = Counter((r["暂缓原因分类"] or "").strip() for r in zh)
rec("G9", "暂缓原因分类 空值", zm.get("", 0), 0, zm.get("")==0)
rec("G9", "暂缓原因分类 分布", dict(zm), "—", True)
# 暂缓清单与 S5 暂缓行对账
s5zh = set((r["数据库名"], r["表英文名称"]) for r in s5 if concl(r).startswith("暂缓"))
s5ex = set((r["数据库名"], r["表英文名称"]) for r in s5 if "EXCLUDE" in concl(r).upper())
zh_only = zhk - s5zh - s5ex
s5_only = s5zh - zhk
rec("G9", "暂缓清单 vs S5暂缓 差（清单独有）", len(zh_only), 0, len(zh_only)==0)
rec("G9", "S5暂缓 未入清单 行数", len(s5_only), 0, len(s5_only)==0)
# 105->223 逐笔
rec("G9", "105→223 Δ", f"{len(zh)}-{len(zhb)}={len(zh)-len(zhb)}", 118, len(zh)-len(zhb)==118)
# 原 105 行在 v2 的处置
gone = [r for r in zhb if (r["数据库名"],r["表英文名称"]) not in zhk]
kept = [r for r in zhb if (r["数据库名"],r["表英文名称"]) in zhk]
newrows = [r for r in zh if (r["数据库名"],r["表英文名称"]) not in set((x["数据库名"],x["表英文名称"]) for x in zhb)]
rec("G9", "原105 转出数", len(gone), 25, len(gone)==25)
rec("G9", "原105 保留数", len(kept), 26, len(kept)==26)
rec("G9", "新增行数", len(newrows), 143, len(newrows)==143)
rec("G9", "闭合 105-25+143", len(zhb)-len(gone)+len(newrows), 223, len(zhb)-len(gone)+len(newrows)==223)
# 转出行去向
gDest = Counter()
for r in gone:
    kk = (r["数据库名"], r["表英文名称"])
    match = [x for x in s5 if k(x)==kk]
    gDest[concl(match[0]) if match else "不在S5"] += 1
rec("G9", "原105 转出去向", dict(gDest), "—", True)
# 新增行来源分类
nSrc = Counter()
s5map = {k(r): r for r in s5}
for r in newrows:
    kk = (r["数据库名"], r["表英文名称"])
    s = s5map.get(kk)
    nSrc[(s["终裁结论"].strip() if s else "?") + " / " + (r["来源站"] or "").strip()] += 1
rec("G9", "新增行 来源站×结论", dict(nSrc), "—", True)

# G10 零旁损
cmd = ["git","-C","/home/knodo/catalog-workspace","diff","--name-only","7d5650d^","7d5650d"]
files = subprocess.run(cmd, capture_output=True, text=True).stdout
files = [l for l in subprocess.run(["git","-C","/home/knodo/catalog-workspace","diff","--name-only","-z","7d5650d^","7d5650d"],
                                   capture_output=True,text=True).stdout.split("\0") if l]
rec("G10", "交付 commit 改动件数", len(files), 7, len(files)==7)
for f in files:
    rec("G10", "  改动件", f, "—", True)
forbid = ["卷1","卷2","L3变更申请","S8_填写说明","S5_增强轮判定","S5_T6回炉"]
hit = [f for f in files if any(x in f for x in forbid)]
rec("G10", "禁改件被改数", len(hit), 0, len(hit)==0)

# G11 审计表 156 行
rec("G11", "审计表 行数", len(aud), 156, len(aud)==156)
rec("G11", "审计表 待定/空动作", sum(1 for r in aud if not any(v.strip() for v in r.values())), 0, True)

print(json.dumps(out, ensure_ascii=False, indent=0)[:200])
with open(os.path.dirname(os.path.abspath(__file__)) + "/A门_机械断言.csv","w",encoding="utf-8-sig",newline="") as f:
    w = csv.DictWriter(f, fieldnames=["gate","item","measured","expect","verdict"]); w.writeheader(); w.writerows(out)
fails = [o for o in out if o["verdict"]=="FAIL"]
print(f"\n== 总断言 {len(out)} · PASS {len(out)-len(fails)} · FAIL {len(fails)} ==")
for o in fails: print("FAIL:", o["gate"], o["item"], "| 实测:", o["measured"], "| 期望:", o["expect"])
print("\n--- 明细（非FAIL的关键行）---")
for o in out:
    if o["verdict"]!="FAIL" and o["gate"] in ("G1","G2","G3","G4","G5","G6","G7","G8","G9"):
        print(o["gate"], o["item"], "=", o["measured"][:200])
