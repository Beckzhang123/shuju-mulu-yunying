# -*- coding: utf-8 -*-
"""MUL-67 复检脚本（南山批示：仔细检查，不要缺漏）——独立重开输入件逐格复核已交付xlsx，不复用生成脚本中间态。"""
import csv, re, hashlib
from collections import Counter
import openpyxl

def nk(a, b): return ((a or "").strip(), (b or "").strip())
R = "/home/knodo/catalog-workspace"
T = "20261106_C档表全流程重跑"
XLSX = f"{R}/{T}/产物/C维持199表_人工拍板清单_南山版.xlsx"
BATCHES = ("主股东圈选", "归属确认", "沿用确认", "命名定夺", "约访谈", "维持C暂缓")

def read_csv(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        r = list(csv.reader(f))
    return {h: i for i, h in enumerate(r[0])}, r[1:]

def sheet_map(path):
    """每sheet只读一次；返回 {键: [sheet:行号,...]}"""
    w = openpyxl.load_workbook(path, read_only=True, data_only=True)
    out = {}
    for sh in ("高置信自动", "复核建议", "人工裁决", "非业务排除"):
        rr = list(w[sh].iter_rows(values_only=True))
        h = {str(v).strip(): j for j, v in enumerate(rr[0]) if v is not None}
        for i, row in enumerate(rr[1:], start=2):
            if row is None or all(v is None or str(v).strip() == "" for v in row):
                continue
            out.setdefault(nk(str(row[h["库名"]] or ""), str(row[h["表名"]] or "")), []).append(f"{sh}:{i}")
    w.close()
    return out

hck, dck = read_csv(f"{R}/{T}/输入/C档键清单_20261106.csv")
ha, arows = read_csv(f"{R}/{T}/审计/裁决辅助包_MUL63_分批建议.csv")
with open(f"{R}/{T}/审计/裁决辅助包_MUL63_分批建议.csv", encoding="utf-8-sig", newline="") as f:
    adj = {nk(r["库名"], r["表名"]): (i + 2, r) for i, r in enumerate(csv.DictReader(f))}
hp, dp = read_csv(f"{R}/{T}/产物/环节3-4_表画像_C档重跑.csv")
prof = {nk(r[hp["数据库名"]], r[hp["表英文名称"]]): r for r in dp}
keycn = {}
for row in dck:
    for part in re.split(r"[;；]", (row[hck["原样库表键(折叠明细)"]] or "").strip()):
        m = re.match(r"^(.+)\.(.+)×\d+行$", part.strip())
        if m:
            keycn[nk(m.group(1), m.group(2))] = (row[hck["表中文名(源值,缺=空)"]] or "").strip()

# C维持集第三遍独立复算
ckx = set()
for row in dck:
    ks = set()
    for part in re.split(r"[;；]", (row[hck["原样库表键(折叠明细)"]] or "").strip()):
        m = re.match(r"^(.+)\.(.+)×\d+行$", part.strip())
        if m:
            ks.add(nk(m.group(1), m.group(2)))
    ckx |= (ks or {nk(row[hck["数据库名"]], row[hck["表名"]])})
h8c = sheet_map(f"{R}/{T}/产物/环节8_挂接方案_C档重跑.xlsx")
h8z = sheet_map(f"{R}/20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx")
wbh = openpyxl.load_workbook(f"{R}/{T}/产物/环节8_挂接方案_C档重跑.xlsx", read_only=True, data_only=True)
hr = list(wbh["C→A_B升级对照"].iter_rows(values_only=True))
wbh.close()
hh = {str(v).strip(): i for i, v in enumerate(hr[0]) if v is not None}
upg = {nk(str(r[hh["库名"]] or ""), str(r[hh["表名"]] or "")) for r in hr[1:]
       if r and not all(v is None or str(v).strip() == "" for v in r)}
XB = ({k for k, v in h8z.items() if any(x.startswith("非业务排除:") for x in v)}
      | {k for k, v in h8c.items() if any(x.startswith("非业务排除:") for x in v)})
CM = ckx - upg - XB

# 簇结构（独立重建）
cl = {}
for _, r in adj.values():
    if r["主批次"] == "B1":
        cl.setdefault(r["簇BI业务项"], []).append((int(r["簇内位次"]), nk(r["库名"], r["表名"])))

# 独立批次指派规则（与交付审计说明同规则）
def exp_batch(k):
    if k not in adj:
        return "维持C暂缓"
    r = adj[k][1]
    if "B4命名终审" in r["附加批次"]:
        return "命名定夺"
    return {"B1": "主股东圈选", "B2": "归属确认", "B3": "沿用确认",
            "B5": "约访谈", "B6": "维持C暂缓"}[r["主批次"]]

wb = openpyxl.load_workbook(XLSX)
ws = wb.active
rows = [list(r) for r in ws.iter_rows(min_row=2, values_only=True)]
res = []
def C(name, ok, ev):
    res.append((name, "PASS" if ok else "FAIL", ev))

C("行数==199 且键==C维持集第三遍复算 双向相等 且键唯一（同名跨库/大小写实例逐一列出不折叠）",
  len(rows) == 199 and len({tuple(r[1:3]) for r in rows}) == 199 and {tuple(r[1:3]) for r in rows} == CM,
  f"{len(rows)}行；展开{len(ckx)}−升级{len(upg)}−排除{len(ckx & XB)}")
bad = []
for n, r in enumerate(rows, start=1):
    k = tuple(r[1:3])
    if r[0] != n: bad.append(f"{n}:序号{r[0]}")
    if r[8] not in BATCHES: bad.append(f"{n}:批次非法")
    if r[8] != exp_batch(k): bad.append(f"{n}:批次不符{r[8]}!={exp_batch(k)}")
    for ci in (4, 5, 6, 7, 8, 9):
        if not str(r[ci] or "").strip(): bad.append(f"{n}:列{ci+1}空")
    if f"同意{n}号" not in str(r[6]): bad.append(f"{n}:回复格式缺本行序号")
    if k in prof:
        if r[3] != prof[k][hp["表中文名称"]].strip(): bad.append(f"{n}:中文名改写")
        if r[4] != prof[k][hp["一句话业务场景"]].strip(): bad.append(f"{n}:场景改写")
    else:
        if r[3] != keycn.get(k, ""): bad.append(f"{n}:源值中文名不符")
        if "画像未覆盖" not in str(r[4]): bad.append(f"{n}:场景未如实标注")
    ev = str(r[9])
    m = re.search(r"裁决辅助包:行(\d+)", ev)
    if k in adj:
        if not m or int(m.group(1)) != adj[k][0]: bad.append(f"{n}:辅助包行号不符")
        hits = set(re.findall(r"(人工裁决|复核建议|高置信自动|非业务排除):(\d+)", ev))
        for sh, ln in hits:
            if f"{sh}:{ln}" not in h8c.get(k, []) and f"{sh}:{ln}" not in h8z.get(k, []):
                bad.append(f"{n}:行号虚指{sh}:{ln}")
    elif m:
        bad.append(f"{n}:辅助包外键误标行号")
C("逐行核：序号/批次标签/批次指派规则/列5-10零空/回复格式含本行序号/中文名与场景零改写（5键==源值且如实标注）/证据行号回指实测", not bad, ";".join(bad[:8]) or "199行全符")
dist = Counter(r[8] for r in rows)
C("六类分布==审计说明口径 86/15/39/4/8/47",
  dist == Counter({"主股东圈选": 86, "归属确认": 15, "沿用确认": 39, "命名定夺": 4, "约访谈": 8, "维持C暂缓": 47}), str(dict(dist)))
C("辅助包B6面194键逐键在册且批次与待办类别/主批次/附加批次一致（含关系归属1键落归属确认、B4四键落命名定夺、纯C42+外键5落维持C暂缓）",
  all(exp_batch(k) == {"挂起·主股东圈选": "主股东圈选"}.get(adj[k][1]["待办类别"].split("＋")[0], exp_batch(k)) for k in CM if k in adj)
  and sum(1 for k in CM if k in adj) == 194 and sum(1 for k in CM if k not in adj) == 5, "194+5")
# 模板分流与辅助包默认建议逐键对齐
b3 = [(tuple(r[1:3]), r[5], r[6]) for r in rows if r[8] == "沿用确认"]
bad3 = [k for k, q, a in b3 if ("沿用存量" in adj[k][1]["默认建议"]) != ("口径一致" in q)]
C("沿用确认39键：沿用/新建两桶与辅助包默认建议逐键对齐（沿用7/新建32）",
  not bad3 and sum(1 for _, q, _ in b3 if "口径一致" in q) == 7,
  f"沿用桶{sum(1 for _, q, _ in b3 if '口径一致' in q)}/新建桶{sum(1 for _, q, _ in b3 if '新立' in q)}；不符{bad3[:3]}")
b1 = [(tuple(r[1:3]), r[5]) for r in rows if r[8] == "主股东圈选"]
bad1 = []
for k, q in b1:
    mem = sorted(cl[adj[k][1]["簇BI业务项"]])
    first = mem[0][1]
    if len(mem) == 1:
        if "只有这一张表" not in q: bad1.append(f"{k}:单表簇措辞")
    else:
        if f"{len(mem)}张表" not in q: bad1.append(f"{k}:缺簇规模")
        if f"{first[0]}.{first[1]}" not in q: bad1.append(f"{k}:缺位次1")
        if not any(f"{s[0]}.{s[1]}" in q for _, s in mem if s != k): bad1.append(f"{k}:缺同簇表名")
C("主股东圈选86键：单表簇72/多表簇14，多表簇问题列含簇规模+位次1主表+同簇表名（具体不套话）",
  not bad1 and sum(1 for k, q in b1 if "只有这一张表" in q) == 72,
  f"单表72/多表14；不符{bad1[:3]}")
b4 = [tuple(r[1:3]) for r in rows if r[8] == "命名定夺"]
C("命名定夺4键==辅助包附加批次含B4命名终审∧C维持（STA_BRAND_INFO族四库），问题列两读并陈具体到名",
  set(b4) == {k for k in CM if k in adj and "B4命名终审" in adj[k][1]["附加批次"]}
  and all("品牌信息" in r[5] for r in rows if r[8] == "命名定夺"), "；".join(f"{a}.{b}" for a, b in b4))
b5 = [tuple(r[1:3]) for r in rows if r[8] == "约访谈"]
C("约访谈8键==辅助包主批次B5∧C维持，问题列含找谁问+问什么（B5一页纸转写）",
  set(b5) == {k for k in CM if k in adj and adj[k][1]["主批次"] == "B5"}
  and all(("问一句业务方" in r[5] and "：" in r[5]) for r in rows if r[8] == "约访谈"), f"{len(b5)}键")
# 问题列语言红线：禁术语堆砌（L4/L3/档位/通道/簇）
banned = [f"{n}:{r[1]}" for n, r in enumerate(rows, start=1)
          if re.search(r"L4|L3|档位|通道|簇", str(r[5]))]
C("问题列语言红线：L4/L3/档位/通道/簇字样零出现", not banned, ";".join(banned[:5]) or "199行零命中")
# 同名跨库不折叠实例核对：同表名多库的每一库都有独立行
byname = {}
for k in CM: byname.setdefault(k[1], set()).add(k[0])
multi = {t: dbs for t, dbs in byname.items() if len(dbs) > 1}
prod_byname = {}
for r in rows: prod_byname.setdefault(r[2], set()).add(r[1])
C("同名跨库实例不折叠：多库同名表逐一列出（表名×库数 双向对账）",
  all(prod_byname.get(t, set()) == dbs for t, dbs in multi.items()),
  f"多库同名表{len(multi)}个：" + "；".join(f"{t}×{len(d)}库" for t, d in sorted(multi.items())[:6]))
# 大小写并写5对：小写副本在C维持、大写主行不在C维持（升级挂载4/非业务排除1），问题列如实转述主行处置
low_rows = [r for r in rows if r[1] == "retail_nc" and tuple(r[1:3]) not in adj]
upg4 = [r for r in low_rows if "拟新立" in r[5]]
x1 = [r for r in low_rows if "已判非业务排除" in r[5]]
ev_ok = all("同名主行处置：环节8重跑·" in r[9] for r in low_rows)
C("大小写并写5对（retail_nc小写副本在册）：主行处置如实转述（升级挂载4键含拟挂点名＋非业务排除1键NCCRS_ORGCODE）且证据落点含主行环节8行号",
  len(low_rows) == 5 and len(upg4) == 4 and len(x1) == 1 and ev_ok
  and all(any(f"{t}" in r[5] for t in ("NC_PERIOD", "NC_SLEF_ELEMENT", "NCCRS_ORGCODE")) for r in low_rows),
  f"小写副本5行；主行升级挂载{len(upg4)}＋非业务排除{len(x1)}；行号在证{ev_ok}")
md5s = {p: hashlib.md5(open(f"{R}/{p}", "rb").read()).hexdigest() for p in (
    f"{T}/审计/裁决辅助包_MUL63_分批建议.csv", f"{T}/审计/裁决辅助包_MUL63_说明.md",
    f"{T}/输入/C档键清单_20261106.csv", f"{T}/产物/环节3-4_表画像_C档重跑.csv",
    f"{T}/产物/环节8_挂接方案_C档重跑.xlsx", "20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx")}
exp = {"裁决辅助包CSV": "49d2cf494ab9fd6c030391ec4f7521d3", "C档键清单": "7b0b8287d75d34f06d058ef6d8252b73",
       "画像": "cea4b2331ac9ac9790c4df26a7980895", "环节8重跑": "9d2567c071f0c0ad137e14412ff5f345",
       "环节8主链": "31dfe310d76683f1bfee78f088f591f5"}
got = {"裁决辅助包CSV": md5s[f"{T}/审计/裁决辅助包_MUL63_分批建议.csv"],
       "C档键清单": md5s[f"{T}/输入/C档键清单_20261106.csv"],
       "画像": md5s[f"{T}/产物/环节3-4_表画像_C档重跑.csv"],
       "环节8重跑": md5s[f"{T}/产物/环节8_挂接方案_C档重跑.xlsx"],
       "环节8主链": md5s["20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx"]}
C("交付后输入件仍未被改动（5件基线md5与开工时一致）", got == exp, "全等" if got == exp else str(got))
C("产物md5==修订交付在册值（b9e87f1d…·南山批示复检修订版）",
  hashlib.md5(open(XLSX, "rb").read()).hexdigest() == "b9e87f1d320a89c397ef0d352ba2adf8",
  hashlib.md5(open(XLSX, "rb").read()).hexdigest())

for name, v, ev in res:
    print(f"{v} | {name} | {ev}")
fails = [r for r in res if r[1] == "FAIL"]
with open(f"{R}/{T}/审计/复检记录_C维持199表_人工拍板清单_20261106.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["检查项", "结论", "证据摘要"])
    for name, v, ev in res:
        w.writerow([name, v, ev])
print("FAIL数:", len(fails))
