# -*- coding: utf-8 -*-
"""QC差分复检 · MUL-67 修订版 e40fc8f（vs 已PASS基线 b994352）
零旁损证明：199×10逐单元格diff——恰5行修订、其余零改动；5行语义锚定环节8重跑两sheet事实；
幂等双跑md5==b9e87f1d…；A13处置核验；审计三件自洽；输入基线再核。
"""
import csv, hashlib, io, os, re, subprocess, sys, zipfile
from collections import Counter, defaultdict
import openpyxl

ROOT = "/home/knodo/catalog-workspace"
T = "20261106_C档表全流程重跑"
W = "/home/knodo/multica_workspaces/belle-catal-7741f1d115a2/mul-67-c5856e5e40cd/workdir"
XLSX = f"{T}/产物/C维持199表_人工拍板清单_南山版.xlsx"
checks = []
def C(idx, name, ok, ev): checks.append((idx, name, "PASS" if ok else "FAIL", ev))
def blob(rev, path):
    return subprocess.run(["git", "-C", ROOT, "show", f"{rev}:{path}"], capture_output=True).stdout
def grid(data):
    open(f"{W}/qc_out/_g.xlsx", "wb").write(data)
    wb = openpyxl.load_workbook(f"{W}/qc_out/_g.xlsx", data_only=True)
    ws = wb.active
    g = [list(r) for r in ws.iter_rows(values_only=True)]
    wb.close()
    return g[0], [r for r in g[1:] if r and not all(v is None or str(v).strip() == "" for v in r)]

BASE, REV = blob("b994352", XLSX), blob("e40fc8f", XLSX)
hb, gb = grid(BASE); hr, gr = grid(REV)
assert hb == hr, "表头变动!"
C(201, "A0·blob三方一致：e40fc8f工件md5==worktree==声明值b9e87f1d…",
  hashlib.md5(REV).hexdigest() == "b9e87f1d320a89c397ef0d352ba2adf8"
  and hashlib.md5(open(f"{ROOT}/{XLSX}", "rb").read()).hexdigest() == "b9e87f1d320a89c397ef0d352ba2adf8",
  hashlib.md5(REV).hexdigest())

# ============ D1 逐单元格diff（零旁损证明） ============
KEYS5 = {("retail_nc", "NCCRS_ORGCODE"), ("retail_nc", "NC_PERIOD"), ("retail_nc", "NC_SLEF_ELEMENT"),
         ("retail_nc", "NC_SLEF_ELEMENTCONDITION"), ("retail_nc", "NC_SLEF_ELEMENTRELATION")}
same_shape = len(gb) == len(gr) == 199 and all(tuple(a[1:3]) == tuple(b[1:3]) and a[0] == b[0] and a[8] == b[8]
                                               for a, b in zip(gb, gr))
diffs = []
for i, (a, b) in enumerate(zip(gb, gr)):
    for j in range(10):
        if str(a[j] or "") != str(b[j] or ""):
            diffs.append((i, j, tuple(a[1:3])))
C(202, "D1·行骨架零变动（199行·序号/库名/表名/批次全同·顺序不变）", same_shape, "199行对齐")
rows_changed = {d[2] for d in diffs}
cols_changed = sorted({d[1] for d in diffs})
COLN = ["序号", "库名", "表英文名", "表中文名", "这张表是干嘛的", "需要您拍板的问题", "建议您怎么办", "候选挂点", "所属批次", "证据落点"]
ok_d1 = same_shape and rows_changed == KEYS5 and set(cols_changed) <= {5, 6, 7, 9} and len(diffs) == 20
C(203, "D1·零旁损：恰5键修订、改动面仅列6问题/列7建议/列8候选挂点/列10证据落点、共20格",
  ok_d1, f"修订键{len(rows_changed)}、列{[COLN[c] for c in cols_changed]}、diff格数{len(diffs)}")
percol = Counter(d[1] for d in diffs)
C(204, "D1·5键的列4/5（中文名/场景）与全表199行其余列零改动",
  all(j not in (3, 4) for _, j, _ in diffs) and all(j in (5, 6, 7, 9) for _, j, _ in diffs),
  f"各列diff计数{ {COLN[k]: v for k, v in percol.items()} }")

# ============ D2 修订5行语义锚定（回环节8重跑两sheet开件核对） ============
h8c_md5 = hashlib.md5(open(f"{ROOT}/{T}/产物/环节8_挂接方案_C档重跑.xlsx", "rb").read()).hexdigest()
C(205, "环节8重跑件仍==基线7fa4e6e零漂移（锚定用件可信）", h8c_md5 == hashlib.md5(blob("7fa4e6e", f"{T}/产物/环节8_挂接方案_C档重跑.xlsx")).hexdigest(), h8c_md5[:10])
wb = openpyxl.load_workbook(f"{ROOT}/{T}/产物/环节8_挂接方案_C档重跑.xlsx", read_only=True, data_only=True)
ws = wb["复核建议"]; rr = list(ws.iter_rows(values_only=True))
h = {str(v).strip(): i for i, v in enumerate(rr[0]) if v is not None}
cand_col = h[next(c for c in h if "候选" in c and "L4" in c)]
FK = {"NC_PERIOD": ("会计期间信息", 43, 75), "NC_SLEF_ELEMENT": ("自定义计算元素口径信息", 44, 76),
      "NC_SLEF_ELEMENTCONDITION": ("自定义计算元素口径信息", 45, 77),
      "NC_SLEF_ELEMENTRELATION": ("自定义计算元素口径信息", 46, 78)}
anchor_bad = []
for tbl, (cand, frow, urow) in FK.items():
    row = rr[frow - 1]  # xlsx行号frow → 索引frow-1（表头1行）
    if not (str(row[h["库名"]]).strip() == "RETAIL_NC" and str(row[h["表名"]]).strip() == tbl
            and str(row[cand_col]).strip() == cand):
        anchor_bad.append(("复核建议", frow, tbl, cand, str(row[cand_col])))
    row2 = None
hu = list(wb["C→A_B升级对照"].iter_rows(values_only=True))
h2 = {str(v).strip(): i for i, v in enumerate(hu[0]) if v is not None}
for tbl, (cand, frow, urow) in FK.items():
    r2 = hu[urow - 1]
    if not (str(r2[h2["库名"]]).strip() == "RETAIL_NC" and str(r2[h2["表名"]]).strip() == tbl):
        anchor_bad.append(("升级对照", urow, tbl))
xrow = list(wb["非业务排除"].iter_rows(values_only=True))[192]  # 193行
hx = {str(v).strip(): i for i, v in enumerate(list(wb["非业务排除"].iter_rows(values_only=True))[0]) if v is not None}
if not (str(xrow[hx["库名"]]).strip() == "RETAIL_NC" and str(xrow[hx["表名"]]).strip() == "NCCRS_ORGCODE"):
    anchor_bad.append(("非业务排除", 193, "NCCRS_ORGCODE"))
wb.close()
C(206, "D2·行号锚==环节8重跑开件实读（复核建议43-46键+候选L4/升级对照75-78键/非业务排除193键）",
  not anchor_bad, f"不符{len(anchor_bad)}例{anchor_bad[:2]}")

sem_bad = []
for r in gr:
    k = (str(r[1]), str(r[2]))
    if k not in KEYS5: continue
    n, tbl = r[0], k[1]
    q, a, c8, ev = str(r[5]), str(r[6]), str(r[7]), str(r[9])
    if k[1] == "NCCRS_ORGCODE":
        okq = "主行已判非业务排除" in q and "RETAIL_NC.NCCRS_ORGCODE" in q
        oka = f"同意{n}号" in a and f"「{n}号优先补画像」" in a and "随主行维持排除" in a
        okc = c8 == "（无——同名主行已判非业务排除）"
        oke = "同名主行处置：环节8重跑·非业务排除:193" in ev
    else:
        cand, frow, urow = FK[tbl]
        okq = "主行已凭同库佐证升级" in q and f"『{cand}』" in q and f"RETAIL_NC.{tbl}" in q
        oka = (f"批注「{n}号并档〔RETAIL_NC.{tbl}〕」" in a and f"同意{n}号维持C暂缓" in a
               and f"随主行挂『{cand}』" in a)
        okc = c8 == f"『{cand}』（随主行RETAIL_NC.{tbl}）"
        oke = f"同名主行处置：环节8重跑·升级对照:{urow}；复核建议:{frow}" in ev
    if not (okq and oka and okc and oke): sem_bad.append((n, tbl, okq, oka, okc, oke))
C(207, "D2·5行修订语义合规（主行处置如实/并档批注格式N==序号/候选挂点逐键对应/主行行号入证据落点）",
  not sem_bad, f"不符{len(sem_bad)}例{sem_bad}")
# 修订行列6术语红线复扫（5行新问题文本）
TERMS = ["L3", "L4", "档位", "通道", "簇", "④", "K09"]
t_hit = [(r[0], t) for r in gr if (str(r[1]), str(r[2])) in KEYS5
         for t in TERMS if t in str(r[5])]
C(208, "D2·修订5行列6术语红线零命中", not t_hit, str(t_hit) if t_hit else "零命中")

# ============ D3 全文件机械复验（继承面+修订面一体） ============
def k2(a, b): return ((a or "").strip(), (b or "").strip())
def rcsv(p):
    rr2 = list(csv.reader(open(os.path.join(ROOT, p), encoding="utf-8-sig")))
    return {h3: i for i, h3 in enumerate(rr2[0])}, rr2[1:]
hck, dck = rcsv(f"{T}/输入/C档键清单_20261106.csv")
ckx = set()
for row in dck:
    det = (row[hck["原样库表键(折叠明细)"]] or "").strip(); ks = set()
    if det:
        for part in re.split(r"[;；]", det):
            m = re.match(r"^(.+)\.(.+)×\d+行$", part.strip())
            if m: ks.add(k2(m.group(1), m.group(2)))
    ckx |= (ks or {k2(row[hck["数据库名"]], row[hck["表名"]])})
wb = openpyxl.load_workbook(f"{ROOT}/{T}/产物/环节8_挂接方案_C档重跑.xlsx", read_only=True, data_only=True)
hu3 = list(wb["C→A_B升级对照"].iter_rows(values_only=True)); wb.close()
h3 = {str(v).strip(): i for i, v in enumerate(hu3[0]) if v is not None}
upg = {k2(str(r[h3["库名"]] or ""), str(r[h3["表名"]] or "")) for r in hu3[1:]
       if r and not all(v is None or str(v).strip() == "" for v in r)}
# 排除∩清单面（304）
def xb_keys(path):
    wb2 = openpyxl.load_workbook(os.path.join(ROOT, path), read_only=True, data_only=True)
    out = set()
    ws2 = wb2["非业务排除"]; rr3 = list(ws2.iter_rows(values_only=True))
    hh3 = {str(v).strip(): i for i, v in enumerate(rr3[0]) if v is not None}
    for row in rr3[1:]:
        if row and not all(v is None or str(v).strip() == "" for v in row):
            out.add(k2(str(row[hh3["库名"]] or ""), str(row[hh3["表名"]] or "")))
    wb2.close(); return out
xb = xb_keys(f"{T}/产物/环节8_挂接方案_C档重跑.xlsx") | xb_keys("20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx")
CM = ckx - upg - (xb & ckx)
pkeys = {(str(r[1]), str(r[2])) for r in gr}
C(209, "D3·修订版仍199行·物理键==C维持集双向相等（独立复算再证）",
  len(gr) == 199 and pkeys == CM, f"{len(gr)}行·双向差{len(pkeys-CM)}/{len(CM-pkeys)}")
dist = Counter(str(r[8]) for r in gr)
C(210, "D3·六类分布不变86/15/39/4/8/47", dict(dist) == {"主股东圈选": 86, "归属确认": 15, "沿用确认": 39, "命名定夺": 4, "约访谈": 8, "维持C暂缓": 47}, str(dict(dist)))
empty = [(r[0], i) for r in gr for i in range(3, 10) if not str(r[i] or "").strip()]
C(211, "D3·列4..10零空（修订行亦然）", not empty, f"{len(empty)}处")
noreply = [r[0] for r in gr if f"同意{r[0]}号" not in str(r[6]) and f"「{r[0]}号" not in str(r[6])]
C(212, "D3·全表批注格式保留（同意N号/「N号…」N==序号）", not noreply, f"缺{len(noreply)}例")

# ============ D5 审计三件自洽 + 输入基线再核 ============
note = blob("e40fc8f", f"{T}/审计/审计说明_C维持199表_人工拍板清单_南山版.md").decode("utf-8")
C(213, "D5·审计说明同步修订（新md5/5键修订链/初版作废声明在册）",
  "b9e87f1d" in note and "e40fc8f" not in "" and ("主行" in note and "并档" in note) and "bba67995" in note,
  f"新md5在册={'b9e87f1d' in note}；5键修订述={'并档' in note}；初版md5留痕={'bba67995' in note}")
selfchk = list(csv.DictReader(io.StringIO(blob("e40fc8f", f"{T}/审计/自检记录_C维持199表_人工拍板清单_20261106.csv").decode("utf-8-sig"))))
allpass = all(r["结论"] in ("PASS", "INFO") for r in selfchk)
md5row = [r for r in selfchk if r["检查项"] == "产物md5"]
a13 = [r for r in selfchk if r["断言号"] == "A13"]
C(214, "D5·自检记录全PASS＋产物md5==b9e87f1d＋A13在册PASS",
  allpass and md5row and md5row[0]["证据摘要"] == "b9e87f1d320a89c397ef0d352ba2adf8" and a13 and a13[0]["结论"] == "PASS",
  f"全PASS={allpass}；A13={a13[0]['结论'] if a13 else '缺失'}")
fj = list(csv.DictReader(io.StringIO(blob("e40fc8f", f"{T}/审计/复检记录_C维持199表_人工拍板清单_20261106.csv").decode("utf-8-sig"))))
C(215, "D5·新增复检记录13项全PASS", len(fj) == 13 and all(r.get("结论") in ("PASS", "INFO") for r in fj),
  f"{len(fj)}行·结论分布{Counter(r.get('结论') for r in fj)}")
BASEIN = {"裁决辅助包CSV": ("7374f1c", f"{T}/审计/裁决辅助包_MUL63_分批建议.csv"),
          "C档键清单": ("7323679", f"{T}/输入/C档键清单_20261106.csv"),
          "C档重跑画像": ("6bf9647", f"{T}/产物/环节3-4_表画像_C档重跑.csv"),
          "环节8重跑": ("7fa4e6e", f"{T}/产物/环节8_挂接方案_C档重跑.xlsx"),
          "环节8主链": ("b880ba4", "20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx")}
drift = [n for n, (c, p) in BASEIN.items() if hashlib.md5(blob(c, p)).hexdigest() != hashlib.md5(open(f"{ROOT}/{p}", "rb").read()).hexdigest()]
C(216, "D5·输入基线5件对象层零漂移（修订未触碰输入）", not drift, f"漂移{drift}" if drift else "全一致")

with open(f"{W}/qc_out/QC差分复检记录_MUL67_e40fc8f.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f); w.writerow(["编号", "检查项", "结论", "证据"])
    for c4 in checks: w.writerow(c4)
fails = [c4 for c4 in checks if c4[2] == "FAIL"]
print(f"=== 差分复检：{len(checks)}项，PASS {len(checks)-len(fails)}，FAIL {len(fails)} ===")
for c4 in checks: print(c4[2], c4[0], c4[1][:58], "|", str(c4[3])[:95])
sys.exit(1 if fails else 0)
