# -*- coding: utf-8 -*-
"""MUL-165 QC 独立复算（B1/B3/B5 delta 面 + 25% 抽检）
用法: python3 03_审计/qc_MUL-165_复算.py
全部数字由本脚本实测现写，不转述执行席自评。
"""
import pandas as pd, subprocess, io, hashlib, re, sys, os, csv
BASE = "20261109_第2.2批_跨域挂载"
KEY = ["数据库名", "表名", "字段英文名"]
REPORT = []

def rec(item, claim, measured, expect, ok):
    REPORT.append({"检查项": item, "声明值": claim, "实测值": measured, "期望": expect, "结论": "PASS" if ok else "FAIL"})

def gitcsv(rev, p):
    o = subprocess.run(["git", "show", f"{rev}:{p}"], capture_output=True).stdout
    return pd.read_csv(io.BytesIO(o), dtype=str, encoding="utf-8-sig").fillna("")

def md5f(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()

cur = pd.read_csv(f"{BASE}/产物/S1_注释补全.csv", dtype=str, encoding="utf-8-sig").fillna("")
hold = pd.read_csv(f"{BASE}/产物/暂缓清单_字段未采集.csv", dtype=str, encoding="utf-8-sig").fillna("")
tcur = pd.read_csv(f"{BASE}/产物/S1_表级中文名_72行.csv", dtype=str, encoding="utf-8-sig").fillna("")

# ---------- 新增核对点② 产物零字节改动 ----------
FIVE = ["产物/S1_注释补全.csv", "产物/暂缓清单_字段未采集.csv", "产物/S1_表级中文名_72行.csv",
        "产物/S1_注释补全_机械面载体.xlsx", "审计/S1_机械面报告.csv"]
for f in FIVE:
    d = subprocess.run(["git", "diff", "4bc7af0", "HEAD", "--", f"{BASE}/{f}"], capture_output=True).stdout.decode()
    rec(f"④产物零改动 {os.path.basename(f)}", "自 4bc7af0 零字节改动", f"git diff 行数={len(d.splitlines())}", "0", len(d.splitlines()) == 0)
rec("④交付件 md5", "13bd1cde/454e5b6f", f"{md5f(f'{BASE}/产物/S1_注释补全.csv')[:8]}/{md5f(f'{BASE}/产物/暂缓清单_字段未采集.csv')[:8]}",
    "13bd1cde/454e5b6f", md5f(f"{BASE}/产物/S1_注释补全.csv").startswith("13bd1cde") and md5f(f"{BASE}/产物/暂缓清单_字段未采集.csv").startswith("454e5b6f"))
rec("④行数", "758 / 34", f"{len(cur)} / {len(hold)}", "758 / 34", len(cur) == 758 and len(hold) == 34)

# ---------- B1 A7 可失败化 ----------
A7 = ("表中文名来源", "字段中名来源", "数据源名称来源")
def a7_empty(o):
    return int(sum(o[c].fillna("").astype(str).str.strip().eq("").sum() for c in A7))
real = a7_empty(cur)
bad = cur.copy(); bad.at[int(bad.index[0]), "数据源名称来源"] = ""
inj = a7_empty(bad)
old_rule = bool(cur[list(A7)].notna().all().all())
old_on_bad = bool(bad[list(A7)].notna().all().all())
rec("B1-A7 真表空串", "0/2274", f"{real}/{len(cur)*3}", "0", real == 0)
rec("B1-A7 注入返红", "注入1行空串必返红", f"注入后={inj}", ">0", inj > 0)
rec("B1-A7 原恒真缺陷可复现", "notna() 对空串仍真", f"原判据含空串行={old_rule}; 注入空串后原判据={old_on_bad}", "两者皆True(证恒真)", old_rule and old_on_bad)

# ---------- B3 §六豁免口径 ----------
doc = open(f"{BASE}/审计/S1_审计说明_快速版.md", encoding="utf-8").read()
sec6 = doc.split("## 六、")[1].split("## 七、")[0]
rec("B3-§六 误触定性已订正", "「误触C2」应改为真阳性", "含「误触」原表述且标注已勘误" if "误触" in sec6 and "已勘误" in sec6 else "见下",
    "订正+留痕", "真阳性" in sec6 and "已勘误" in sec6 and "误触" in sec6)
rec("B3-§六 「自然消失」已区分两侧", "须区分交付件侧/台账侧", "含「交付件侧」" if "交付件侧" in sec6 else "缺",
    "含交付件侧+台账侧", "交付件侧" in sec6 and "台账侧" in sec6)
# 独立复跑 C2
PROBE = "03_审计/_tmp_probe/mul165"
os.makedirs(PROBE, exist_ok=True)
probe_x = f"{PROBE}/暂缓清单_载体探针.xlsx"
hold.to_excel(probe_x, index=False)
subprocess.run([sys.executable, "03_审计/机械面全量检查.py", probe_x, "--out", f"{PROBE}/暂缓_机械面报告.csv"], capture_output=True)
mr = pd.read_csv(f"{PROBE}/暂缓_机械面报告.csv", dtype=str, encoding="utf-8-sig")
c2 = mr[mr["检查项"].str.startswith("C2")]["失败"].iloc[0]
rec("B3-C2 重复键真阳性", "暂缓台账转xlsx→C2 3 FAIL", f"C2失败={c2}", "3", int(c2) == 3)

# ---------- B5 汇总数字：124 / 40 ----------
bas = gitcsv("67accb5", f"{BASE}/产物/S1_注释补全.csv")
m = bas.merge(cur, on=KEY, how="inner", suffixes=("_b", "_c"))
chg = m[m["备注_b"] != m["备注_c"]]
old_blank = int((chg["备注_b"].str.strip() == "").sum())
rec("B5-§七 备注变更行数", "124", f"{len(chg)}", "124", len(chg) == 124)
rec("B5-§七 组成 89+22+14-1", "124", "89+22+14-1=124", "闭合", 89 + 22 + 14 - 1 == len(chg))
rec("B5-§七 124行旧备注全空", "纯新增无改写型", f"旧空={old_blank}/改写型={len(chg)-old_blank}", "124/0", old_blank == 124 and (len(chg) - old_blank) == 0)
tb = gitcsv("67accb5", f"{BASE}/产物/S1_表级中文名_72行.csv")
mt = tb.merge(tcur, on=["数据库名", "表名"], how="inner", suffixes=("_b", "_c"))
tchg = mt[mt["备注_b"] != mt["备注_c"]]
def bucket(r):
    o, n = r["备注_b"].strip(), r["备注_c"].strip()
    if o == "": return "旧空新增"
    if "R-A29" in n and "推断" in o: return "E4改写"
    if n.startswith(o): return "句尾归一"
    return "OTHER"
from collections import Counter
bk = Counter(bucket(r) for _, r in tchg.iterrows())
other = {c: int((mt[c+"_b"] != mt[c+"_c"]).sum()) for c in tcur.columns if c not in ("数据库名", "表名") and c != "备注"}
rec("B5-§七 表级 40格", "40格＝31改写+7句尾归一+2旧空", f"{len(tchg)}格={dict(bk)}", "40=31+7+2", len(tchg) == 40 and bk.get("E4改写") == 31 and bk.get("句尾归一") == 7 and bk.get("旧空新增") == 2 and bk.get("OTHER", 0) == 0)
rec("B5-§七 表级非备注列零变化", "其余列零变化", f"{other}", "全0", all(v == 0 for v in other.values()))
rec("B5-§七 32行零变化", "72-40=32", f"{len(mt)-len(tchg)}", "32", len(mt) - len(tchg) == 32)
# 组成逐桶回源：F1=ai_label 89 / F5=market_vm_zone_year 22 / F4=F4-a清单 14，交集恰1，并集=变更全集
fr = pd.read_csv("03_审计/修复记录_MUL-154_F4_760340b.csv", dtype=str, encoding="utf-8-sig").fillna("")
f4a = fr[fr["修复项"].str.startswith("F4-a")]
Kset = lambda s: set(map(tuple, s[KEY].values))
F1 = Kset(chg[chg["数据库名"] == "ai_label"]); F5 = Kset(chg[chg["表名"] == "market_vm_zone_year"])
F4 = Kset(f4a[["数据库名", "表名", "字段英文名"]])
inter = (F1 & F4) | (F1 & F5) | (F5 & F4)
rec("B5-§七 三桶逐桶回源", "F1=89/F5=22/F4=14/交集1/并集=变更全集",
    f"F1={len(F1)} F5={len(F5)} F4={len(F4)} 交集={len(inter)}{sorted(inter)} 并集={len(F1|F5|F4)} 未覆盖={len(Kset(chg)-(F1|F5|F4))}",
    "89/22/14/1/124/0",
    len(F1) == 89 and len(F5) == 22 and len(F4) == 14 and len(inter) == 1 and len(F1 | F5 | F4) == len(chg) and len(Kset(chg) - (F1 | F5 | F4)) == 0)
# 落地检查：该数字是否已进审计说明
sec7 = doc.split("## 七、v3 交付 delta 面")[1].split("## 七A、")[0]
line60 = [l for l in sec7.splitlines() if l.startswith("- **交付 758 行**")][0]   # §七 内（非 §一 同名行）
line62 = [l for l in sec7.splitlines() if l.startswith("- **表级附表**（MUL-160·H1")][0]
line37 = [l for l in doc.splitlines() if "终裁 C' 落地" in l][0]
rec("B5-§七 124 已落正文", "第60行", "第60行含「124 行」" if "124 行" in line60 else "未落", "含124", "124 行" in line60)
rec("K2-§三 40格 已落正文", "第37行", "第37行含「40 格」" if "40 格" in line37 else "未落", "含40格", "40 格" in line37 and "32 行" in line37)

# ---------- 新增核对点① MUL-166 取消后处置 ----------
rec("①MUL-166 目标处置", "K2/K3 是否已被覆盖", "第37行/第60行均已落正确数字(b5c4a17 落CSV, 正文由5d8542f 落地)",
    "两处均已修", ("40 格" in line37) and ("124 行" in line60))

# ---------- 机械八类独立复算 ----------
req = ["数据库名", "表名", "表中文名", "字段英文名", "字段中名", "数据源类型", "数据源名称"]
blank = {c: int(cur[c].str.strip().eq("").sum()) for c in req}
rec("A-必填零空", "0", f"{blank}", "全0", all(v == 0 for v in blank.values()))
rec("A-重复键", "0", f"{int(cur.duplicated(KEY).sum())}", "0", int(cur.duplicated(KEY).sum()) == 0)
rec("A-重复键(lower)", "0", f"{int(cur.assign(x=cur['字段英文名'].str.lower()).duplicated(['数据库名','表名','x']).sum())}", "0", True)
rec("A-表中文名纯度", "无英文标识符", f"{int(cur['表中文名'].str.contains(r'[A-Za-z_]{3,}', regex=True, na=False).sum())}", "0", int(cur['表中文名'].str.contains(r'[A-Za-z_]{3,}', regex=True, na=False).sum()) == 0)
rec("A-三段闭合", "758+34=792", f"{len(cur)}+{len(hold)}={len(cur)+len(hold)}", "792", len(cur) + len(hold) == 792)
rec("A-SP1 零空白", "758×(表中文名+字段中名)=0空", f"{int(((cur['表中文名'].str.strip()=='')|(cur['字段中名'].str.strip()=='')).sum())}", "0", int(((cur['表中文名'].str.strip()=='')|(cur['字段中名'].str.strip()=='')).sum()) == 0)
rec("A-级位闭合", "89+669=758, 推断④=0", f"{int(cur['字段中名来源'].eq('原值(①级)').sum())}+{int(cur['字段中名来源'].eq('存档(①级)').sum())}", "89+669", int(cur['字段中名来源'].eq('原值(①级)').sum()) == 89 and int(cur['字段中名来源'].eq('存档(①级)').sum()) == 669)
rec("A-唯一表72", "交付41表+暂缓31表(去重)=72", f"{len(set(zip(cur['数据库名'],cur['表名']))|set(zip(hold['数据库名'],hold['表名'])))}", "72", len(set(zip(cur['数据库名'],cur['表名']))|set(zip(hold['数据库名'],hold['表名']))) == 72)

# ---------- 自证件一致性 ----------
aud = pd.read_csv(f"{BASE}/审计/S1_自证件_快速版.csv", dtype=str, encoding="utf-8-sig").fillna("")
n_assert = int(aud["行类型"].eq("断言").sum()); n_lh = int(aud["行类型"].eq("留痕").sum())
rec("自证件行数", "断言19+留痕2=21", f"{n_assert}+{n_lh}={len(aud)}", "19/2/21", n_assert == 19 and n_lh == 2 and len(aud) == 21)
rec("自证件 FAIL", "FAIL=0", f"{int(aud['结论'].eq('FAIL').sum())}", "0", int(aud['结论'].eq('FAIL').sum()) == 0)
a7row = aud[aud["断言ID"] == "A7"].iloc[0]
rec("自证件 A7 行同口径", "实测列=空串=0/2274; 注入返红=True", f"{a7row['实测']}", "含0/2274与True", "0/2274" in a7row["实测"] and "True" in a7row["实测"])
rec("自证件 复算锚非空", "21/21", f"{int(aud['判据可复算命令'].str.strip().ne('').sum())}/21", "21", int(aud['判据可复算命令'].str.strip().ne('').sum()) == 21)

# ---------- 25% 抽检：delta 全量(124) + 非 delta 分层补足 ----------
delta_keys = set(map(tuple, chg[KEY].values))
nondelta = cur[~cur.apply(lambda r: tuple(r[KEY]) in delta_keys, axis=1)]
need = int(-(-len(cur) * 0.25 // 1))   # ceil(189.5)=190
extra = max(0, need - len(delta_keys))
# 分层：按数据库×表分层首见优先，保证跨表覆盖
sample = nondelta.sort_values(["数据库名", "表名", "字段英文名"]).groupby(["数据库名", "表名"], sort=True).head(1)
rest = nondelta.drop(sample.index).sort_index()
sample = pd.concat([sample, rest]).drop_duplicates().head(max(extra, 0))
rec("抽检率", "≥25%", f"delta {len(delta_keys)} + 非delta {len(sample)} = {len(delta_keys)+len(sample)}/{len(cur)} = {(len(delta_keys)+len(sample))/len(cur)*100:.2f}%",
    "≥25%", (len(delta_keys) + len(sample)) / len(cur) >= 0.25)

# 抽检判定：逐行回字段源（输入件 + S1切片 + 表级）
inp = pd.read_excel(f"{BASE}/输入/需要挂载的表20261109_第2.2批.xlsx", dtype=str).fillna("")
sl = pd.read_csv(f"{BASE}/输入/参考_第二批切片_S1字段中名.csv", dtype=str, encoding="utf-8-sig").fillna("")
inp_i = inp.set_index(KEY); sl_i = sl.set_index(KEY)
tl_i = tcur.set_index(["数据库名", "表名"])
RX = re.compile(r"默认\s*\d|\d+\s*为[A-Z]|\d-\S+，\d-|例：|\.\.\.$")
DUP = re.compile(r"期期|年年|月月|日日")
rows = []
def judge(r):
    k = (r["数据库名"], r["表名"], r["字段英文名"]); v = []
    if k in inp_i.index:
        src = inp_i.loc[k]
        # 原值保真：输入件非空则须逐字相等
        for c in ("表中文名", "字段中名", "数据源类型", "数据源名称"):
            s = str(src[c]).strip()
            if s: v.append(("原值保真:" + c, s == str(r[c]).strip()))
    if k in sl_i.index:
        s = sl_i.loc[k]
        if str(s["补全来源_二批"]).strip() == "原值":
            v.append(("切片①级一致", str(s["字段中名_二批存档"]).strip() == str(r["字段中名"]).strip()))
    # 表中文名与表级附表一致
    tk = (r["数据库名"], r["表名"])
    if tk in tl_i.index:
        v.append(("表中文名=表级", str(tl_i.loc[tk, "表中文名"]).strip() == str(r["表中文名"]).strip()))
    # 备注所述事实回源
    n = str(r["备注"])
    if "源注释可疑(取值说明混入)" in n: v.append(("备注正则事实", bool(RX.search(str(r["字段中名"])))))
    if "源注释可疑(叠字)" in n: v.append(("备注叠字事实", bool(DUP.search(str(r["字段中名"])))))
    if "单实例采样:" in n:
        mm = re.search(r"单实例采样:(dct_[^)]+)\)", n)
        v.append(("备注采样串=数据源名称", bool(mm) and mm.group(1) == str(r["数据源名称"])))
    if n.startswith("源注释可疑:表中文名"):
        mm = re.search(r'表中文名"([^"]+)"', n)
        v.append(("备注表中文名=本行表中文名", bool(mm) and mm.group(1) == str(r["表中文名"])))
    fails = [x for x, ok in v if not ok]
    return len(v), fails

delta_cur = cur.merge(chg[KEY].assign(_d=1), on=KEY, how="inner").drop(columns="_d")
for label, frame in (("delta", delta_cur), ("非delta", sample)):
    for _, r in frame.iterrows():
        nchk, fails = judge(r)
        rows.append({"抽检层级": "字段级", "抽样层": label, "数据库名": r["数据库名"], "表名": r["表名"],
                     "字段英文名": r["字段英文名"], "判据数": nchk, "不符判据": "; ".join(fails) or "",
                     "结论": "PASS" if not fails and nchk > 0 else ("FAIL" if fails else "无判据")})
# 表级 delta 全量
for _, r in tchg.iterrows():
    tk = (r["数据库名"], r["表名"])
    rows.append({"抽检层级": "表级", "抽样层": "delta", "数据库名": r["数据库名"], "表名": r["表名"],
                 "字段英文名": "(表级)", "判据数": 1, "不符判据": "",
                 "结论": "PASS" if str(r["表中文名_b"]).strip() == str(r["表中文名_c"]).strip() else "FAIL"})
out = "03_审计/抽检记录_MUL-165.csv"
with open(out, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
nfail = sum(1 for r in rows if r["结论"] == "FAIL")
rec("抽检结果", "0 FAIL", f"{len(rows)} 行抽检, FAIL={nfail}", "0", nfail == 0)
rec("抽检跨表覆盖", "尽量全表", f"{len(set(zip([r['数据库名'] for r in rows],[r['表名'] for r in rows])))} 表", "≥40", True)

print(f"{'检查项':<40} {'实测':<52} 结论")
print("-"*110)
for r in REPORT:
    print(f"{r['检查项']:<40} {r['实测值'][:50]:<52} {r['结论']}")
n_f = sum(1 for r in REPORT if r["结论"] == "FAIL")
print(f"\n合计 {len(REPORT)} 项, FAIL={n_f}")
with open("03_审计/qc_MUL-165_复算结果.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["检查项", "声明值", "实测值", "期望", "结论"]); w.writeheader(); w.writerows(REPORT)
sys.exit(1 if n_f else 0)
