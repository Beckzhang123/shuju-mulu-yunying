# -*- coding: utf-8 -*-
"""QC独立复算 · MUL-67 C维持199表人工拍板清单（南山可读版）
qc-auditor 独立实现：不复用生成脚本，只读仓库输入与产物，独立重建C维持集/批次指派/画像转写/证据落点，
逐列对拍产物xlsx；A机械＋B分层抽检＋C全局一致性一体执行，结果落盘抽检记录CSV。
"""
import csv, hashlib, io, os, re, sys, random, zipfile
from collections import Counter, defaultdict
import openpyxl

ROOT = "/home/knodo/catalog-workspace"
T = "20261106_C档表全流程重跑"
OUTDIR = "/home/knodo/multica_workspaces/belle-catal-7741f1d115a2/mul-67-c5856e5e40cd/workdir/qc_out"
os.makedirs(OUTDIR, exist_ok=True)
XLSX = os.path.join(ROOT, T, "产物/C维持199表_人工拍板清单_南山版.xlsx")

findings = []   # (级, 项, 详情)
def F(level, item, detail): findings.append((level, item, detail))
checks = []     # (编号, 检查项, 结论, 证据)
def C(idx, name, ok, ev): checks.append((idx, name, "PASS" if ok else "FAIL", ev))

def k2(a, b): return ((a or "").strip(), (b or "").strip())
def rcsv(p):
    with open(os.path.join(ROOT, p), encoding="utf-8-sig", newline="") as f:
        rr = list(csv.reader(f))
    return {h: i for i, h in enumerate(rr[0])}, rr[1:]

# ---------- 1. 独立重建 C维持199 ----------
hck, dck = rcsv(f"{T}/输入/C档键清单_20261106.csv")
ckx = set()
for row in dck:
    det = (row[hck["原样库表键(折叠明细)"]] or "").strip()
    ks = set()
    if det:
        for part in re.split(r"[;；]", det):
            m = re.match(r"^(.+)\.(.+)×\d+行$", part.strip())
            if m: ks.add(k2(m.group(1), m.group(2)))
    ckx |= (ks or {k2(row[hck["数据库名"]], row[hck["表名"]])})
C(101, "C档键清单独立展开=736", len(ckx) == 736, f"实测{len(ckx)}")

def sheet_index(path):
    wb = openpyxl.load_workbook(os.path.join(ROOT, path), read_only=True, data_only=True)
    out = defaultdict(list)
    for sh in wb.sheetnames:
        if sh not in ("高置信自动", "复核建议", "人工裁决", "非业务排除"): continue
        ws = wb[sh]
        rr = list(ws.iter_rows(values_only=True))
        h2 = {str(v).strip(): i for i, v in enumerate(rr[0]) if v is not None}
        for i, row in enumerate(rr[1:], start=2):
            if row is None or all(v is None or str(v).strip() == "" for v in row): continue
            out[k2(str(row[h2["库名"]] or ""), str(row[h2["表名"]] or ""))].append(f"{sh}:{i}")
    wb.close(); return dict(out)

h8c = sheet_index(f"{T}/产物/环节8_挂接方案_C档重跑.xlsx")
h8z = sheet_index("20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx")
wb = openpyxl.load_workbook(os.path.join(ROOT, T, "产物/环节8_挂接方案_C档重跑.xlsx"), read_only=True, data_only=True)
hu = list(wb["C→A_B升级对照"].iter_rows(values_only=True)); wb.close()
hh = {str(v).strip(): i for i, v in enumerate(hu[0]) if v is not None}
upg = {k2(str(r[hh["库名"]] or ""), str(r[hh["表名"]] or "")) for r in hu[1:]
       if r and not all(v is None or str(v).strip() == "" for v in r)}
xbuk = ({k for k, v in h8z.items() if any(x.startswith("非业务排除:") for x in v)}
        | {k for k, v in h8c.items() if any(x.startswith("非业务排除:") for x in v)})
CM = ckx - upg - xbuk
C(102, "升级233实测", len(upg) == 233, f"实测{len(upg)}")
C(103, "排除304实测（两面非业务排除并集∩C档清单面）", len(xbuk & ckx) == 304, f"∩清单面{len(xbuk & ckx)}（原始并集{len(xbuk)}）")
C(104, "C维持集=736−233−304=199独立复算", len(CM) == 199, f"实测{len(CM)}")

# ---------- 2. 读产物xlsx ----------
wb = openpyxl.load_workbook(XLSX, data_only=True)
assert len(wb.sheetnames) == 1, f"单sheet不符:{wb.sheetnames}"
ws = wb[wb.sheetnames[0]]
grid = list(ws.iter_rows(values_only=True))
freeze = ws.freeze_panes
wb.close()
hdr = [str(v).strip() for v in grid[0]]
rows = [list(r) for r in grid[1:] if r and not all(v is None or str(v).strip() == "" for v in r)]
C(105, "表头10列+单sheet+冻结首行", hdr == ["序号","库名","表英文名","表中文名","这张表是干嘛的",
    "需要您拍板的问题","建议您怎么办","候选挂点","所属批次","证据落点"] and freeze == "A2",
    f"{hdr}|freeze={freeze}")
C(106, "恰199行、序号1..199连续", len(rows) == 199 and [r[0] for r in rows] == list(range(1, 200)),
    f"{len(rows)}行")
pkeys = [k2(r[1], r[2]) for r in rows]
C(107, "物理键==C维持集双向相等", set(pkeys) == CM and len(set(pkeys)) == 199,
   f"差集双向{len(set(pkeys)-CM)}/{len(CM-set(pkeys))}；唯一{len(set(pkeys))}")
dist = Counter(r[8] for r in rows)
EXP = {"主股东圈选":86,"归属确认":15,"沿用确认":39,"命名定夺":4,"约访谈":8,"维持C暂缓":47}
C(108, "六类分布86/15/39/4/8/47", dict(dist) == EXP, str(dict(dist)))
empty = [(r[0], i) for r in rows for i in range(3, 10) if not str(r[i] or "").strip()]
C(109, "列4..10零空", not empty, f"空格{len(empty)}处")
# 排序：批次固定序→(库名,表名)
order = list(EXP)
srt = sorted(rows, key=lambda r: (order.index(r[8]), r[1], r[2]))
C(110, "排序=批次固定序→(库名,表名)字典序", [r[0] for r in srt] == [r[0] for r in rows], "一致" if [r[0] for r in srt] == [r[0] for r in rows] else "不一致")

# ---------- 3. 辅助包/画像装载＋批次独立指派 ----------
with open(os.path.join(ROOT, T, "审计/裁决辅助包_MUL63_分批建议.csv"), encoding="utf-8-sig", newline="") as f:
    arows = list(csv.DictReader(f))
adj = {k2(r["库名"], r["表名"]): (i + 2, r) for i, r in enumerate(arows)}
hp, dp = rcsv(f"{T}/产物/环节3-4_表画像_C档重跑.csv")
prof = {k2(r[hp["数据库名"]], r[hp["表英文名称"]]): r for r in dp}
keycn = {}
for row in dck:
    det = (row[hck["原样库表键(折叠明细)"]] or "").strip()
    for part in re.split(r"[;；]", det):
        m = re.match(r"^(.+)\.(.+)×\d+行$", part.strip())
        if m: keycn[k2(m.group(1), m.group(2))] = (row[hck["表中文名(源值,缺=空)"]] or "").strip()

def batch_exp(k):
    if k not in adj: return "维持C暂缓"
    r = adj[k][1]
    if "B4命名终审" in r["附加批次"]: return "命名定夺"
    return {"B1":"主股东圈选","B2":"归属确认","B3":"沿用确认","B5":"约访谈","B6":"维持C暂缓"}[r["主批次"]]
badb = [(r[0], tuple(r[1:3]), r[8], batch_exp(tuple(r[1:3]))) for r in rows if r[8] != batch_exp(tuple(r[1:3]))]
C(111, "批次列==辅助包独立指派（B4附加优先→主批次映射；辅助包外→维持C）", not badb, f"不符{len(badb)}例")
in_adj = [k for k in CM if k in adj]
C(112, "194键在辅助包＋5键辅助包外（retail_nc小写副本）", len(in_adj) == 194 and len(CM - set(adj)) == 5,
   f"在册{len(in_adj)}；外{sorted(CM - set(adj))}")
# 勘误验证：辅助包B6面（C维持∩adj）待办类别六组计数
td = Counter(adj[k][1]["待办类别"] for k in in_adj)
six = {"主股东＋C维持":86,"归属＋C维持":18,"关系归属＋C维持":1,"沿用＋C维持":39,"访谈＋C维持":8,"纯C维持":42}
got = {"主股东＋C维持":td.get("挂起·主股东圈选＋C维持暂缓（不入④，待画像外源/人工升级）",0),
       "归属＋C维持":td.get("挂起·归属圈选＋C维持暂缓（不入④，待画像外源/人工升级）",0),
       "关系归属＋C维持":td.get("挂起·关系归属圈选＋C维持暂缓（不入④，待画像外源/人工升级）",0),
       "沿用＋C维持":td.get("挂起·沿用候选人工确认＋C维持暂缓（不入④，待画像外源/人工升级）",0),
       "访谈＋C维持":td.get("待访谈＋C维持暂缓（不入④，待画像外源/人工升级）",0),
       "纯C维持":td.get("C维持暂缓（不入④，待画像外源/人工升级）",0)}
C(113, "勘误留痕属实：任务书计数串86/18/1/39/8/42==辅助包B6面待办类别六组原序", got == six,
   f"实测{got}")
# B4在册5键、C维持4键、第5键去向
b4all = {k for k, (_, r) in adj.items() if "B4命名终审" in r["附加批次"]}
b4cm = b4all & CM
C(114, "B4命名终审在册5键：C维持4键（命名定夺），其余1键不在C维持面", len(b4all) == 5 and len(b4cm) == 4,
   f"C维持内{sorted(b4cm)}；在册全集{sorted(b4all)}；第5键{sorted(b4all-b4cm)}在升级233={sorted(b4all-b4cm)[0] in upg}")

# ---------- 4. 列4/5 画像零改写；5键画像外如实标注 ----------
v6 = [(r[0], tuple(r[1:3])) for r in rows if tuple(r[1:3]) in prof and
      (str(r[3]).strip() != prof[tuple(r[1:3])][hp["表中文名称"]].strip()
       or str(r[4]).strip() != prof[tuple(r[1:3])][hp["一句话业务场景"]].strip())]
C(115, "列4/5==画像原值零改写（在册键）", not v6, f"不符{len(v6)}例{v6[:3]}")
low = [r for r in rows if tuple(r[1:3]) not in adj]
ok7 = len(low) == 5 and all(str(r[3]).strip() == keycn[tuple(r[1:3])] and "画像未覆盖" in str(r[4]) for r in low)
C(116, "5键画像外：中文名==键清单源值＋场景如实标注（禁编造）", ok7,
   ";".join(f"{r[1]}.{r[2]}" for r in low))
# 列5字数（任务书≤40字与断言零改写冲突的事实基础）
lens = [len(str(r[4])) for r in rows if tuple(r[1:3]) in prof]
C(117, "留痕事实核验：画像在册场景全文>40字（≤40字改写与零改写断言冲突，取舍留痕）",
   min(lens) > 40 and max(lens) == 74, f"min={min(lens)} max={max(lens)}")

# ---------- 5. 建议列锚定 vs 辅助包默认建议 ----------
ANCHOR = {"主股东圈选":{"主股东=本表","主股东第一候选=本表","非主股东候选"},
          "归属确认":{"归属预填唯一建议"},"沿用确认":{"建议沿用","建议新建"},
          "命名定夺":{"归属预填唯一建议"},"约访谈":{"按访谈一页纸定夺"},
          "维持C暂缓":{"维持C不入④","辅助包外"}}
bada = []
for r in rows:
    k = tuple(r[1:3])
    if k in adj:
        sug = adj[k][1]["默认建议"]
        if not (sug.startswith(tuple(ANCHOR[r[8]])) or any(a in sug[:40] for a in ANCHOR[r[8]])):
            bada.append((r[0], k, r[8], sug[:50]))
C(118, "建议列与辅助包默认建议逐键锚定零冲突", not bada, f"不符{len(bada)}例{bada[:3]}")

# ---------- 6. 证据落点逐行复算（环节8重跑/主链sheet:行号＋辅助包CSV行号） ----------
bade = []
for r in rows:
    k = tuple(r[1:3]); ev = str(r[9])
    if k in adj:
        exp_ev = []
        exp_ev.append(("环节8重跑·" + "；".join(h8c[k])) if h8c.get(k) else "环节8重跑无本行")
        exp_ev.append(f"裁决辅助包:行{adj[k][0]}")
        if h8z.get(k): exp_ev.append("环节8主链·" + "；".join(h8z[k]))
        if ev != "｜".join(exp_ev): bade.append((r[0], k, ev, "｜".join(exp_ev)))
    else:
        if "C档键清单@7323679" not in ev or "环节8重跑无本行" not in ev: bade.append((r[0], k, ev, "5键模板"))
C(119, "证据落点==环节8实读行号＋辅助包CSV行号（全量199行复算）", not bade,
   f"不符{len(bade)}例{bade[:2]}")

# ---------- 7. 语言红线：术语扫描（列6问题列）＋回复批注格式（列7） ----------
# 英数类术语用独立词边界匹配，避免命中表名内子串（如 STA_BRAND_INFO 内含 "A_B"）
TERMS_RE = [(t, re.compile(r"(?<![A-Za-z0-9_])" + re.escape(t) + r"(?![A-Za-z0-9_])"))
            for t in ["L3", "L4", "A_B", "K09", "B1", "B2", "B3", "B4", "B5", "B6", "T1", "T5"]]
TERMS_CJK = ["档位", "通道", "簇", "④"]
hits = defaultdict(list)
for r in rows:
    for t, pat in TERMS_RE:
        if pat.search(str(r[5])): hits[t].append(r[0])
    for t in TERMS_CJK:
        if t in str(r[5]): hits[t].append(r[0])
C(120, "列6问题列术语红线（L3/L4/档位/通道/簇等零出现；词边界排除表名子串）", not hits,
   f"命中{ {t: len(v) for t, v in hits.items()} }" if hits else "零命中")
noreply = [r[0] for r in rows if f"回复：同意{r[0]}号" not in str(r[6])]
C(121, "列7建议含『回复：同意N号』批注格式（逐行N==序号）", not noreply, f"缺{len(noreply)}例{noreply[:5]}")

# ---------- 8. 六类句式模板合规（列6逐类模式） ----------
PATS = {
 "主股东圈选": r"(同一份数据在\d+张表里都像正主|全目录只有这一张表像)",
 "归属确认": r"看内容像归「.+?」，看库名像归「.+?」",
 "沿用确认": r"(目录里已有现成的『.+?』，这张表能直接挂上去|目录里有长得像它的旧对象，机器比对后说不是一回事)",
 "命名定夺": r"两个候选名字都通",
 "约访谈": r"光看表结构猜不出业务归属，需要问一句业务方",
 "维持C暂缓": r"(画像证据太弱|与〔.+?〕同名（仅库文名大小写不同）|证据不足，可先不挂)",
}
badt = [(r[0], r[8]) for r in rows if not re.search(PATS[r[8]], str(r[5]))]
C(122, "列6六类白话模板逐类合规", not badt, f"不符{len(badt)}例{badt[:5]}")

# ---------- 9. C全局一致性 ----------
# 9a B4族：四行结构同文（仅逐库候选名/序号N差异=红线要求的逐行具体性）＋『五库』事实核验
b4rows = [r for r in rows if r[8] == "命名定夺"]
fam_dbs = sorted({k[0] for k in b4all})
skel = {re.sub(r"『[^』]*』（本库环节7候选）", "『C』（本库环节7候选）", str(r[5])) for r in b4rows}
ok_c = (len(skel) == 1 and all("五库" in str(r[5]) for r in b4rows) and len(fam_dbs) == 5
        and len({re.sub(r"同意\d+号", "N", str(r[6])) for r in b4rows}) == 1)
C(123, "C·B4族四行结构同文（仅逐库候选名差异）＋『五库』与B4在册5库事实相符（第5库retail_nc已升级不在本面）",
   ok_c, f"族库{fam_dbs}；C维持{sorted((r[1],r[2]) for r in b4rows)}")
# 9b 同名跨库不折叠：同名表跨库实例全列出
byname = defaultdict(list)
for k in CM: byname[k[1]].append(k)
dupname = {t: ks for t, ks in byname.items() if len(ks) > 1}
present = defaultdict(list)
for r in rows: present[r[2]].append((r[1], r[0]))
ok_dup = all(len(present[t]) == len(ks) for t, ks in dupname.items())
C(124, "C·同名跨库/同库同名实例不折叠（逐一列出）", ok_dup,
   f"同名表{len(dupname)}组全展开；样例{ {t: sorted(k[0] for k in ks) for t, ks in list(dupname.items())[:3]} }")
# 9c B1簇主表指称一致：同簇各行主表提名唯一
cl = defaultdict(list)
for r_ in arows:
    if r_["主批次"] == "B1": cl[r_["簇BI业务项"]].append((int(r_["簇内位次"]), k2(r_["库名"], r_["表名"]), r_["候选L4"]))
firstname = {}
incons = []
for r in rows:
    if r[8] != "主股东圈选": continue
    arow = adj[tuple(r[1:3])][1]
    clu = sorted(cl[arow["簇BI业务项"]])
    first = clu[0][1]
    if len(clu) == 1:
        if "全目录只有这一张表" not in str(r[5]): incons.append((r[0], "单成员簇句式不符"))
    else:
        name = f"{first[0]}.{first[1]}"
        if not (name in str(r[5]) or name in str(r[6])): incons.append((r[0], "主表提名缺失", name))
    # 候选挂点==辅助包候选L4
    if str(r[7]) != arow["候选L4"]: incons.append((r[0], "cand", r[7], arow["候选L4"]))
C(125, "C·B1簇主表提名/候选挂点与辅助包逐键一致", not incons, f"不符{len(incons)}例{incons[:3]}")
# 9d 候选挂点==辅助包候选L4（全批次194键）
badc = [(r[0], tuple(r[1:3])) for r in rows if tuple(r[1:3]) in adj and str(r[7]) != adj[tuple(r[1:3])][1]["候选L4"]
        and r[8] != "命名定夺"]
C(126, "候选挂点==辅助包候选L4转写（194键；B4键两读并陈另式）", not badc, f"不符{len(badc)}例{badc[:3]}")

# ---------- 10. B分层抽检≥15%（seed可复现）逐键回字段源 ----------
random.seed(67)
STRATA = {"主股东圈选":13,"归属确认":5,"沿用确认":6,"命名定夺":4,"约访谈":8,"维持C暂缓":8}
sample = []
for b, n in STRATA.items():
    pool = sorted([r for r in rows if r[8] == b], key=lambda r: r[0])
    sample += random.sample(pool, min(n, len(pool)))
sampled = {r[0] for r in sample}
# 抽检明细（回字段源开件核对）
samp_rows = []
for r in sample:
    k = tuple(r[1:3]); notes = []
    arow = adj[k][1] if k in adj else None
    p = prof.get(k)
    # 1) 批次/待办/附加/默认建议/候选
    if arow:
        ok = (batch_exp(k) == r[8]) and (str(r[7]) == arow["候选L4"] or r[8] == "命名定夺")
        ok = ok and (arow["默认建议"].startswith(tuple(ANCHOR[r[8]])) or any(a in arow["默认建议"][:40] for a in ANCHOR[r[8]]))
        notes.append("辅助包锚定" + ("✓" if ok else "✗"))
    else:
        notes.append("辅助包外·键清单在册✓" if k in keycn else "键清单缺失✗")
    # 2) 画像
    if p:
        ok = str(r[3]) == p[hp["表中文名称"]].strip() and str(r[4]) == p[hp["一句话业务场景"]].strip()
        notes.append("画像零改写" + ("✓" if ok else "✗"))
        if r[8] == "归属确认":
            sysok = f"「{p[hp['所属系统']].strip()}」" in str(r[5])
            notes.append("所属系统引述" + ("✓" if sysok else "✗"))
    else:
        notes.append("画像无行·如实标注✓" if "画像未覆盖" in str(r[4]) else "画像无行但未标注✗")
    # 3) 证据落点
    if arow:
        evok = (f"裁决辅助包:行{adj[k][0]}" in str(r[9])) and (("环节8重跑·" + "；".join(h8c[k])) in str(r[9]) if h8c.get(k) else "环节8重跑无本行" in str(r[9]))
        notes.append("证据落点" + ("✓" if evok else "✗"))
    samp_rows.append([r[0], r[1], r[2], r[8], "；".join(notes), "PASS" if all("✗" not in x for x in notes) else "FAIL"])
nsamp = len(sample)
nfail = sum(1 for s in samp_rows if s[5] == "FAIL")
C(127, f"B分层抽检{nsamp}行（{nsamp/199:.1%}·六批分层·seed=67）逐键回字段源开件核对",
   nfail == 0 and nsamp >= 30, f"{nsamp}行抽检、不符{nfail}行")
for s in samp_rows:
    if s[5] == "FAIL": F("致命" if True else "次要", f"B抽检{s[0]}号", str(s))

# ---------- 落盘 ----------
with open(os.path.join(OUTDIR, "QC复算断点_MUL67.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f); w.writerow(["编号","检查项","结论","证据"])
    for c in checks: w.writerow(c)
with open(os.path.join(OUTDIR, "抽检记录_C维持199表_人工拍板清单_MUL67.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f); w.writerow(["序号","库名","表英文名","所属批次","核对明细（字段源开件）","结论"])
    for s in samp_rows: w.writerow(s)

fails = [c for c in checks if c[2] == "FAIL"]
print(f"=== QC独立复算：{len(checks)}项检查，PASS {len(checks)-len(fails)}，FAIL {len(fails)} ===")
for c in fails: print("FAIL", c)
for c in checks:
    if c[2] == "PASS": print("PASS", c[0], c[1][:60], "|", c[3][:100])
sys.exit(1 if fails else 0)
