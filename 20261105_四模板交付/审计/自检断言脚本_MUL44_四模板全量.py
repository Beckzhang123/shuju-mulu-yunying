# -*- coding: utf-8 -*-
"""MUL-44 四模板交付·自检断言脚本（技能§4全项，独立从源复算，不采信构建脚本自述）
结果：审计/自检记录_四模板交付_MUL44.csv + 审计/md5清单_四模板交付_MUL44.txt
断言不可失败=未断言；幂等校验=重跑执行脚本后产物md5逐一相同。
"""
import csv, io, os, re, subprocess, hashlib
from collections import Counter, defaultdict
import openpyxl

REPO = "/home/knodo/catalog-workspace"
TDIR = f"{REPO}/20261105_数据目录挂载任务"
PDIR = f"{REPO}/20261105_四模板交付"
OUT = f"{PDIR}/产物"
INP = f"{PDIR}/输入"
AUD = f"{PDIR}/审计"
SRC_EXT = f"{INP}/盘点输入_标准化模板_20261103.xlsx"
BASELINE = "5cdd846"

results = []
def chk(item, ok, detail=""):
    results.append((item, "PASS" if ok else "FAIL", detail))
    if not ok:
        with open(f"{AUD}/自检记录_四模板交付_MUL44.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f); w.writerow(["断言项", "结果", "明细"]); w.writerows(results)
        raise SystemExit(f"[断言失败] {item}: {detail}")
    return ok

def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""): h.update(chunk)
    return h.hexdigest()

def rows_of(ws):
    return [list(r) for r in ws.iter_rows(values_only=True)]

# ---------- 源侧独立复算 ----------
def git(*a):
    return subprocess.run(["git", "-C", REPO] + list(a), capture_output=True, text=True, check=True).stdout.strip()

def src_bytes(relpath):
    r = subprocess.run(["git", "-C", REPO, "show", f"{BASELINE}:{relpath}"], capture_output=True, check=True)
    return r.stdout

_hj2_text = src_bytes("20261105_数据目录挂载任务/产物/环节2_注释补全_数据目录挂载.csv").decode("utf-8-sig")
hj2 = [r for r in list(csv.reader(io.StringIO(_hj2_text)))[1:] if r]
keys2 = {}
line2 = {}
for i, r in enumerate(csv.reader(io.StringIO(_hj2_text)), 1):
    if i > 1 and r:
        k = (r[7].strip(), r[0].strip(), r[2].strip())
        keys2.setdefault(k, (r[1].strip(), r[4].strip()))
        line2.setdefault(k, i)
dbt = defaultdict(set)
for (d, t, fl) in keys2: dbt[d].add(t)
tables2 = defaultdict(set)
for (d, t, fl) in keys2: tables2[(d, t)].add(fl)

wb = openpyxl.load_workbook(SRC_EXT, read_only=True)
ext_sum = [r for r in wb["数据源概要"].iter_rows(min_row=2, values_only=True) if r and r[0]]
ext_det = {(str(r[0]).strip(), str(r[1]).strip(), str(r[3]).strip()): r
           for r in wb["物理表-字段明细"].iter_rows(min_row=2, values_only=True) if r and r[0]}
wb.close()
ext_by_db = {str(r[4]).strip(): r for r in ext_sum}

prof = {(r[8].strip(), r[0].strip()): r for r in list(csv.reader(io.StringIO(src_bytes("20261105_数据目录挂载任务/产物/环节3-4_表画像_数据目录挂载.csv").decode("utf-8-sig"))))[1:] if r}

wb = openpyxl.load_workbook(io.BytesIO(src_bytes("20261105_数据目录挂载任务/产物/环节7_L4归并报告_数据目录挂载.xlsx")), read_only=True)
r01 = list(wb["01_三选一决策总表"].iter_rows(values_only=True))
cand_dec = {str(r[0]).strip(): (i, str(r[7]).strip()) for i, r in enumerate(r01[2:], 3) if r and r[0]}
cand_tab = defaultdict(set)
for r in wb["03_属性级归属明细_范围内"].iter_rows(min_row=3, values_only=True):
    if r and r[4]: cand_tab[str(r[4]).strip()].add(str(r[1]).strip())
wb.close()
new_all = {c: v for c, v in cand_dec.items() if v[1].startswith("新建")}

wb = openpyxl.load_workbook(io.BytesIO(src_bytes("20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx")), read_only=True)
A = [r for r in wb["高置信自动"].iter_rows(min_row=2, values_only=True) if r and r[1]]
B = [r for r in wb["复核建议"].iter_rows(min_row=2, values_only=True) if r and r[1]]
C = [r for r in wb["人工裁决"].iter_rows(min_row=2, values_only=True) if r and r[1]]
X = [r for r in wb["非业务排除"].iter_rows(min_row=2, values_only=True) if r and r[1]]
wb.close()

def last_slot(p):
    p = str(p or "").strip()
    m = re.search(r"只建L4（挂靠 (.+?)）\s*$", p)
    if m: return m.group(1).strip()
    return p.split("/")[-1].strip() if p else ""
cand_ls = defaultdict(Counter)
for r in list(A) + list(B):
    if r and r[5]: cand_ls[str(r[5]).strip()][last_slot(r[6])] += 1

wb = openpyxl.load_workbook(io.BytesIO(src_bytes("04_知识/业务数据目录_混合20261103.xlsx")), read_only=True)
it = wb["业务数据目录"].iter_rows(values_only=True); next(it)
l3_attr = {}; l4n = set(); l3n = set(); mix_n = 0
for r in it:
    if not (r and any(c is not None for c in r)): continue
    mix_n += 1
    l1 = str(r[0]).strip() if r[0] else ""; l2 = str(r[1]).strip() if r[1] else ""
    l3 = str(r[3]).strip() if r[3] else ""; l4 = str(r[4]).strip() if r[4] else ""
    if l3: l3n.add(l3); l3_attr.setdefault(l3, set()).add((l1, l2))
    if l4: l4n.add(l4)
wb.close()

EXP_NEW = 207; exp_anchor_ok = {c: list(cand_ls[c])[0] for c in new_all if c in cand_ls and len(cand_ls[c]) == 1}
EXP_HIT_L4 = sorted(c for c in exp_anchor_ok if c in l4n)
EXP_HIT_L3 = sorted(c for c in exp_anchor_ok if c in l3n)
EXP_C3 = sorted(c for c in exp_anchor_ok if c not in l4n and c not in l3n)
EXP_AB = defaultdict(list)
for sh, rows in [("高置信自动", A), ("复核建议", B)]:
    for i, r in enumerate(rows, 2): EXP_AB[(str(r[0]).strip(), str(r[1]).strip())].append((sh, i))
EXP_T4 = sorted(EXP_AB)
f4keys = set()
for k in EXP_T4:
    for fl in tables2.get(k, ()): f4keys.add((k[0], k[1], fl))
EXP_F4_HIT = {k for k in f4keys if k in ext_det}
EXP_TF = {(k[1], k[2]) for k in EXP_F4_HIT}

# ---------- 交付件读取 ----------
F1, F2, F3, F4 = (f"{OUT}/①数据资产盘点_输入_填充.xlsx", f"{OUT}/②L3变更申请.xlsx",
                  f"{OUT}/③L4L5变更申请.xlsx", f"{OUT}/④业务表挂载目录输入.xlsx")
for p in [F1, F2, F3, F4, f"{OUT}/暂缓清单.csv", f"{OUT}/填写说明.md"]:
    chk("产物存在", os.path.exists(p), p)
w1 = openpyxl.load_workbook(F1, read_only=True); s1s = rows_of(w1["数据源概要"]); s1d = rows_of(w1["物理表-字段明细"])
w3 = openpyxl.load_workbook(F3, read_only=True); s3 = rows_of(w3["变更申请明细"]); s3_pre = rows_of(w3["同名预检留痕"])
w4 = openpyxl.load_workbook(F4, read_only=True); s4s = rows_of(w4["表基本信息"]); s4f = rows_of(w4["字段信息"])
w2 = openpyxl.load_workbook(F2, read_only=True); s2 = rows_of(w2["L3变更申请明细"])
chk("②情况说明sheet在位", "情况说明" in w2.sheetnames)
chk("③留痕sheet在位", "同名预检留痕" in w3.sheetnames and "情况说明" in w3.sheetnames)
chk("①模板填写说明sheet保留", "填写说明" in w1.sheetnames)
chk("④模板填写说明sheet保留", "填写说明" in w4.sheetnames)

HDR1S = ["序号", "所属业务系统", "所属部门", "需求对接人", "数据库名", "数据库描述", "表数量", "数据库类型", "数据环境", "备注"]
HDR1D = ["数据库名", "表名", "表注释/描述", "字段名", "字段类型", "字段注释", "是否主键/外键", "样例数据", "备注"]
HDR2 = ["*变更类型", "*L1数据域", "*L2数据主题", "*L3业务对象名称", "L3业务对象定义", "变更后名称", "下架原因分类", "下架原因说明", "*申请理由"]
HDR3 = ["*序号", "*变更类型", "*L1数据域", "*L2数据主题", "*L3业务对象", "L4逻辑实体名称", "被合并L4名称", "物理表名", "L5逻辑属性名称", "L5英文名/字段名", "替代L4名称", "*变更原因说明"]
HDR4S = ["序号", "所属业务系统", "数据库名", "表名", "表注释/描述", "表类型", "操作场景", "被替换的旧表名", "需求提出部门", "需求对接人", "数据治理对接人", "备注"]
HDR4F = ["所属表名", "字段名", "字段类型", "字段注释", "是否主键/外键", "样例数据"]
chk("①概要列头逐字=原件", [str(c) for c in s1s[0]] == HDR1S, str(s1s[0]))
chk("①明细列头逐字=原件", [str(c) for c in s1d[0]] == HDR1D)
chk("②列头逐字=原件", [str(c) for c in s2[0]] == HDR2)
chk("③列头逐字=原件", [str(c) for c in s3[0]] == HDR3)
chk("④表列头逐字=原件", [str(c) for c in s4s[0]] == HDR4S)
chk("④字段列头逐字=原件", [str(c) for c in s4f[0]] == HDR4F)

d1s = [r for r in s1s[1:] if any(c not in (None, "") for c in r)]
d1d = [r for r in s1d[1:] if any(c not in (None, "") for c in r)]
d2 = [r for r in s2[1:] if any(c not in (None, "") for c in r)]
d3 = [r for r in s3[1:] if any(c not in (None, "") for c in r)]
d4s = [r for r in s4s[1:] if any(c not in (None, "") for c in r)]
d4f = [r for r in s4f[1:] if any(c not in (None, "") for c in r)]

# ---------- 断言1：示例行=0 ----------
def no_example(rows, name):
    bad = [i for i, r in enumerate(rows, 2) if any("（示例）" in str(c) or "示例" == str(c).strip() for c in r)]
    chk(f"{name}示例行=0", not bad, f"r{bad[:3]}")
    tbad = [i for i, r in enumerate(rows, 2) if any(isinstance(c, str) and c.strip().startswith("（示例）") for c in r)]
    chk(f"{name}无示例标记", not tbad)
no_example(d1s, "①概要"); no_example(d1d, "①明细"); no_example(d2, "②"); no_example(d3, "③"); no_example(d4s, "④表"); no_example(d4f, "④字段")
chk("④字段无模板示例残留", not any(str(r[0]) == "tbl_refund_apply" and str(r[1]) == "refund_id" for r in d4f))
chk("①明细无模板示例残留", not any(str(r[1]) == "tbl_refund_apply" for r in d1d))

# ---------- 断言2：行数对账 ----------
chk("①概要行=环节2库数63", len(d1s) == len(dbt) == 63, f"{len(d1s)} vs {len(dbt)}")
chk("①明细行=命中键40,836", len(d1d) == len([k for k in keys2 if k in ext_det]) == 40836, str(len(d1d)))
chk("②行=本域T5终审通过项0", len(d2) == 0)
chk("③行=新建207−同名2−锚定14=191", len(d3) == len(EXP_C3) == 191, f"{len(d3)} vs {len(EXP_C3)}")
chk("④表行=A+B档物理键423", len(d4s) == len(EXP_T4) == 423, f"{len(d4s)} vs {len(EXP_T4)}")
chk("④字段行=命中键按模板键去重", len(d4f) == len(EXP_TF), f"{len(d4f)} vs {len(EXP_TF)}")

# ---------- 断言3：必填列零空 ----------
def req_nonempty(rows, idxs, name):
    empt = [(i, j) for i, r in enumerate(rows, 2) for j in idxs if str(r[j]).strip() in ("", "None")]
    chk(f"{name}必填列零空", not empt, f"{empt[:5]}")
req_nonempty(d1s, [0, 1, 2, 3, 4], "①概要(序号/系统/部门/对接人/库名)")
req_nonempty(d1d, [0, 1, 3, 4], "①明细(库名/表名/字段名/类型)")
req_nonempty(d3, [0, 1, 2, 3, 4, 5, 7, 11], "③(序号/类型/L1/L2/L3/L4/物理表/原因)")
req_nonempty(d4s, [0, 1, 2, 3, 5, 6, 8, 9, 10], "④表(序号/系统/库名/表名/表类型/操作场景/需求三列)")

# ---------- 断言4：枚举零越界 ----------
SIX = {"主数据表", "事务数据表", "配置表", "日志表", "临时表", "其他"}
chk("④表类型∈六值", all(str(r[5]).strip() in SIX for r in d4s))
chk("④操作场景∈{新增挂载,替换旧表}", all(str(r[6]).strip() in ("新增挂载", "替换旧表") for r in d4s))
chk("③变更类型=L4新增", all(str(r[1]).strip() == "L4新增" for r in d3))
mix_pairs = {p for v in l3_attr.values() for p in v}
bad_l12 = [(r[0], r[2], r[3], r[4]) for r in d3 if (str(r[2]).strip(), str(r[3]).strip()) not in mix_pairs]
chk("③ L1/L2配对合法（=目录实际归属对）", not bad_l12, str(bad_l12[:3]))
chk("③ L2无复合式", all("｜" not in str(r[3]) and "|" not in str(r[3]) for r in d3))

# ---------- 断言5：逐值回源（全量核对） ----------
bad = []
def s(v):  # xlsx空单元格读回None=源空串
    return "" if v is None else str(v).strip()
for r in d1d:
    k = (s(r[0]), s(r[1]), s(r[3]))
    if k not in ext_det or k not in keys2: bad.append(k); continue
    if s(r[4]) != s(ext_det[k][4]): bad.append(("type", k))
    if s(r[2]) != keys2[k][0] or s(r[5]) != keys2[k][1]: bad.append(("cmt", k))
chk("①明细40,836行逐值回源（键/类型/注释=外源+环节2）", not bad, f"{len(bad)} {bad[:3]}")
bad = [r[0] for r in d1s if str(r[6]) != str(len(dbt.get(str(r[4]).strip(), ()))) or str(r[3]).strip() != "张北海"]
chk("①概要表数量=环节2分库表数且对接人=张北海", not bad, str(bad[:3]))
bad = []
for r in d3:
    c = str(r[5]).strip(); l3 = str(r[4]).strip()
    if c not in new_all: bad.append(("notnew", c)); continue
    if l3 != exp_anchor_ok.get(c): bad.append(("anchor", c, l3, exp_anchor_ok.get(c)))
    if "、".join(sorted(cand_tab.get(c, set()))) != str(r[7]).strip(): bad.append(("tabs", c))
    if len(str(r[11]).strip()) < 20: bad.append(("reason<20", c))
    if c in l3n or c in l4n: bad.append(("same-name leaked", c))
chk("③191行逐值回源（新建集/锚定末槽/03表源/原因≥20字/同名零泄漏）", not bad, f"{len(bad)} {bad[:3]}")
bad = []
for r in d4s:
    k = (str(r[2]).strip(), str(r[3]).strip())
    if k not in EXP_AB: bad.append(("notAB", k))
    if str(r[6]).strip() != "新增挂载": bad.append(("scene", k))
    if s(r[7]) != "": bad.append(("old", k))
    if (str(r[8]).strip(), str(r[9]).strip(), str(r[10]).strip()) != ("数据治理组", "张北海", "张北海"): bad.append(("const", k))
    if "表类型证据" not in str(r[11]): bad.append(("evidence", k))
    if str(r[5]).strip() == "其他" and "类型待源" not in str(r[11]): bad.append(("其他无注", k))
chk("④423行逐值回源（档键/场景/常量/证据指针/其他+待源）", not bad, f"{len(bad)} {bad[:3]}")
bad = []
for r in d4f:
    tkey = (str(r[0]).strip(), str(r[1]).strip())
    if tkey not in EXP_TF: bad.append(tkey); continue
    if str(r[2]).strip() != "未知": bad.append(("type", tkey))
chk("④字段行键∈命中集且类型=外源『未知』口径", not bad, str(bad[:3]))

# ---------- 断言6：同名预检留痕（快照时间戳+命中处置+口径） ----------
pre_text = "\n".join(f"{r[0]}|{r[1]}" for r in s3_pre if r)
chk("留痕含主源缺口说明", "014平台导出目录快照" in pre_text and "G-1" in pre_text)
chk("留痕含备用源+时间戳", "47,375" in pre_text and BASELINE[:7] in pre_text)
chk("留痕含命中处置", "调货任务信息" in pre_text and "退换货信息" in pre_text and "转暂缓" in pre_text)
chk("留痕含计数口径注记", "按L4名去重" in pre_text and "去重=207" in pre_text)
chk("留痕含正反向探针", "主订单信息" in pre_text and "MUL44探针不存在实体XYZ" in pre_text)

# ---------- 断言7：暂缓清单完备（五类） ----------
with open(f"{OUT}/暂缓清单.csv", encoding="utf-8-sig") as f:
    dfr = [r for r in list(csv.reader(f))[1:] if r]
cats = Counter(r[4] for r in dfr)
chk("暂缓五类齐备", set(cats) == {"跨链冲突", "同名命中", "人工档", "存量变更", "无类型外源"}, str(dict(cats)))
chk("暂缓逐行有原因+指针", all(str(r[5]).strip() and str(r[6]).strip() for r in dfr))
chk("暂缓跨链冲突=1", cats["跨链冲突"] == 1)
chk("暂缓同名命中=2", cats["同名命中"] == 2)
chk("暂缓人工档=1126+274+8+6", cats["人工档"] == len(C) + len(X) + 8 + 6, str(cats["人工档"]))
chk("暂缓存量变更=环节7 06清单8", cats["存量变更"] == 8)
chk("暂缓无类型外源=228+203", cats["无类型外源"] == (len(keys2) - len([k for k in keys2 if k in ext_det])) + (len(f4keys) - len(EXP_F4_HIT)) == 431, str(cats["无类型外源"]))
chk("暂缓对象≠交付对象（同名命中不在③交付）", not any(str(r[3]) in {x[5] for x in d3} for r in dfr if r[4] == "同名命中"))

# ---------- 断言8：基线与零漂移 ----------
chk("基线commit真实", git("cat-file", "-t", BASELINE) == "commit")
chk("5cdd846..HEAD链路产物零漂移", git("diff", "--name-only", BASELINE, "HEAD", "--", "20261105_数据目录挂载任务/产物/", "04_知识/") == "")

# ---------- 断言9：幂等（重跑执行脚本，md5逐一相同） ----------
artifacts = ["①数据资产盘点_输入_填充.xlsx", "②L3变更申请.xlsx", "③L4L5变更申请.xlsx",
             "④业务表挂载目录输入.xlsx", "暂缓清单.csv", "填写说明.md"]
before = {a: md5(f"{OUT}/{a}") for a in artifacts}
subprocess.run(["python3", f"{AUD}/执行脚本_MUL44_四模板全量.py"], check=True, capture_output=True)
after = {a: md5(f"{OUT}/{a}") for a in artifacts}
chk("幂等：重跑零变更", before == after, str({k: (before[k][:8], after[k][:8]) for k in before if before[k] != after[k]}))

# ---------- 落盘 ----------
with open(f"{AUD}/自检记录_四模板交付_MUL44.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f); w.writerow(["断言项", "结果", "明细"]); w.writerows(results)
head = git("rev-parse", "HEAD")
with open(f"{AUD}/md5清单_四模板交付_MUL44.txt", "w", encoding="utf-8", newline="") as f:
    f.write(f"MUL-44 四模板交付产物md5清单（输入基线={BASELINE}；本清单随交付commit入库，"
            f"产物文件字节=commit树内字节，独立复算：git show <commit>:<path> 比对）\n")
    f.write(f"生成时工作树HEAD={head}（交付commit在其后，仅新增本任务夹文件）\n")
    for a in artifacts:
        f.write(f"{after[a]}  20261105_四模板交付/产物/{a}\n")
npass = sum(1 for _, r, _ in results if r == "PASS")
print(f"ASSERT OK: {npass}/{len(results)} PASS")
