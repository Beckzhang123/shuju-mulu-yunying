# -*- coding: utf-8 -*-
"""
QC复算脚本 · MUL-66 三面归一全量画像汇总 · 独立质检（qc-auditor）
不采信执行者自评：全部断言以字段源（11件输入原件+git对象层）为证据独立重算。
产出：审计/抽检记录_环节3-4_表画像_三面归一_MUL66.csv（分层抽检逐行留痕）
退出码：任一致命FAIL=1。
"""
import csv, hashlib, io, os, re, subprocess, sys, random
from math import ceil
import openpyxl

ROOT = "/home/knodo/catalog-workspace"
T = "20261105_数据目录挂载任务"
ART = os.path.join(ROOT, T, "产物/环节3-4_表画像_全量三面归一汇总.csv")
REC = os.path.join(ROOT, T, "审计/抽检记录_环节3-4_表画像_三面归一_MUL66.csv")

P = {  # 输入件: (路径, 基线commit)
    "huanjie2": (f"{T}/产物/环节2_注释补全_数据目录挂载.csv", "e707b42"),
    "profile_zl": (f"{T}/产物/环节3-4_表画像_数据目录挂载.csv", "4cbd381"),
    "profile_kr": ("20261105_无基线外表扩范围画像/产物/环节3-4_表画像_无基线外表扩范围.csv", "6abd034"),
    "profile_cc": ("20261106_C档表全流程重跑/产物/环节3-4_表画像_C档重跑.csv", "6bf9647"),
    "d4_v10": ("20261105_四模板交付/产物/④业务表挂载目录输入.xlsx", "aebba28"),
    "d4_v11": ("20261105_四模板交付/产物/④业务表挂载目录输入_增量v1.1.xlsx", "95e0284"),
    "d4_v12": ("20261106_C档表全流程重跑/产物/④业务表挂载目录输入_增量v1.2.xlsx", "aad8fea"),
    "h8_zl": (f"{T}/产物/环节8_挂接方案_数据目录挂载.xlsx", "b880ba4"),
    "h8_cc": ("20261106_C档表全流程重跑/产物/环节8_挂接方案_C档重跑.xlsx", "7fa4e6e"),
    "c_keys": ("20261106_C档表全流程重跑/输入/C档键清单_20261106.csv", "7323679"),
    "adj_pack": ("20261106_C档表全流程重跑/审计/裁决辅助包_MUL63_分批建议.csv", "7374f1c"),
}

RESULTS = []   # (检查类别, 检查项, 覆盖量, 结论, 证据摘要)
DETAIL = []    # B分层抽检逐行
fatal = 0

def rec(cat, item, cov, ok, ev):
    global fatal
    RESULTS.append((cat, item, cov, "PASS" if ok else "FAIL", ev))
    if not ok:
        fatal += 1
    return ok

def obs(cat, item, cov, ev):
    RESULTS.append((cat, item, cov, "留痕", ev))

def md5f(b): return hashlib.md5(b).hexdigest()
def nk(db, tbl): return ((db or "").strip(), (tbl or "").strip())

def read_csv(p):
    with open(os.path.join(ROOT, p), encoding="utf-8-sig", newline="") as f:
        r = list(csv.reader(f))
    return {h: i for i, h in enumerate(r[0])}, r[0], r[1:]

_SHEET_CACHE = {}
def sheet(p, name):
    if (p, name) in _SHEET_CACHE:
        return _SHEET_CACHE[(p, name)]
    wb = openpyxl.load_workbook(os.path.join(ROOT, p), read_only=True, data_only=True)
    if name not in wb.sheetnames:
        wb.close(); raise KeyError(f"{p}:{name}")
    ws = wb[name]
    rows = list(ws.iter_rows(values_only=True))
    wb.close()
    h = {str(v).strip(): i for i, v in enumerate(rows[0]) if v is not None}
    _SHEET_CACHE[(p, name)] = (h, rows[1:])
    return h, rows[1:]

# ============ A0 git对象层独立取证 ============
a0_bad = []
for k, (p, c) in P.items():
    wt = md5f(open(os.path.join(ROOT, p), "rb").read())
    blob = subprocess.run(["git", "show", f"{c}:{p}"], capture_output=True, cwd=ROOT).stdout
    gc = md5f(blob) if blob else "MISSING"
    if wt != gc:
        a0_bad.append(f"{k}:{wt[:8]}!={gc[:8]}")
rec("A0独立取证", "11件输入=基线commit对象层字节（git show逐一回读）", f"{len(P)}件",
    not a0_bad, "全部wt==commit blob；工件md5=942c93225184b181f90d2740cf844d45与交付评论一致" if not a0_bad else ";".join(a0_bad))

# ============ 装载（一律动态表头索引，不假设列位） ============
h2, _, d2 = read_csv(P["huanjie2"][0])
faces, face_meta = {}, {}
for tag, pk in (("主链", "profile_zl"), ("扩范围", "profile_kr"), ("C档重跑", "profile_cc")):
    h, hdr, d = read_csv(P[pk][0])
    m, dup = {}, 0
    for i, row in enumerate(d, start=2):  # CSV逻辑行号：表头计1
        key = nk(row[h["数据库名"]], row[h["表英文名称"]])
        if key in m: dup += 1
        m[key] = {"row": i, "cn": row[h["表中文名称"]], "sys": row[h["所属系统"]],
                  "mod": row[h["所属系统的功能模块"]], "bi": row[h["所属BI业务项"]],
                  "role": row[h["表的作用"]], "scene": row[h["一句话业务场景"]],
                  "nonbiz": row[h["是否非业务表"]],
                  "grade": row[h["依据分级"]] if "依据分级" in h else "",
                  "basis": row[h["依据说明"]] if "依据说明" in h else ""}
    faces[tag] = m
    face_meta[tag] = (P[pk][0].split("/")[-1], len(d), dup, hdr)
ZL, KR, CC = set(faces["主链"]), set(faces["扩范围"]), set(faces["C档重跑"])

# 环节2全集（独立复得）
uni, order, cn1 = {}, [], {}
for row in d2:
    key = nk(row[h2["数据库名"]], row[h2["表名"]])
    if key not in uni:
        uni[key] = key; order.append(key); cn1[key] = ""
    c = (row[h2["表中文名"]] or "").strip()
    if c and not cn1[key]: cn1[key] = c

# ④三版本（表基本信息）
d4 = {}
d4_cnt = {}
for pk, ver in (("d4_v10", "v1.0"), ("d4_v11", "v1.1"), ("d4_v12", "v1.2段")):
    h, rows = sheet(P[pk][0], "表基本信息")
    dbi, tbi = h["数据库名"], h["表名"]
    n = 0
    for i, r in enumerate(rows, start=2):
        if r is None or all(v is None or str(v).strip() == "" for v in r): continue
        d4.setdefault(nk(str(r[dbi] or ""), str(r[tbi] or "")), []).append((ver, P[pk][0].split("/")[-1], i))
        n += 1
    d4_cnt[pk] = n
AB = set(d4)

# 环节8两面（四判定sheet + C→A_B升级对照）
def h8_maps(pk):
    out = {}
    for sh in ("高置信自动", "复核建议", "人工裁决", "非业务排除"):
        h, rows = sheet(P[pk][0], sh)
        dbi, tbi = h["库名"], h["表名"]
        for i, r in enumerate(rows, start=2):
            if r is None or all(v is None or str(v).strip() == "" for v in r): continue
            out.setdefault(nk(str(r[dbi] or ""), str(r[tbi] or "")), []).append(f"{sh}:{i}")
    return out
h8z, h8c = h8_maps("h8_zl"), h8_maps("h8_cc")
XZ = {k for k, v in h8z.items() if any(x.startswith("非业务排除:") for x in v)}
XC = {k for k, v in h8c.items() if any(x.startswith("非业务排除:") for x in v)}
XBUK = XZ | XC
hu, hrows = sheet(P["h8_cc"][0], "C→A_B升级对照")
upg = {}
PR7 = hu["画像CSV行号"]
for i, r in enumerate(hrows, start=2):
    if r is None or all(v is None or str(v).strip() == "" for v in r): continue
    upg[nk(str(r[hu["库名"]] or ""), str(r[hu["表名"]] or ""))] = {"row": i,
        "prof_row": str(r[PR7]).strip() if r[PR7] is not None else ""}
# 裁决辅助包
ha, _, da = read_csv(P["adj_pack"][0])
adj = {nk(r[ha["库名"]], r[ha["表名"]]): i for i, r in enumerate(da, start=2)}
# C档键清单展开
hck, _, dck = read_csv(P["c_keys"][0])
ck0 = {nk(r[hck["数据库名"]], r[hck["表名"]]) for r in dck}
ckx = set()
for r in dck:
    k0 = nk(r[hck["数据库名"]], r[hck["表名"]])
    det = (r[hck["原样库表键(折叠明细)"]] or "").strip()
    ks = set()
    if det:
        for part in re.split(r"[;；]", det):
            m = re.match(r"^(.+)\.(.+)×\d+行$", part.strip())
            if m: ks.add(nk(m.group(1), m.group(2)))
    ckx |= (ks or {k0})

# ============ 装载产物 ============
with open(ART, encoding="utf-8-sig", newline="") as f:
    ar = list(csv.reader(f))
HDR_A, A = ar[0], ar[1:]
col = {h: i for i, h in enumerate(HDR_A)}
PROF8 = ["所属系统", "所属系统的功能模块", "所属BI业务项", "表的作用", "一句话业务场景", "是否非业务表", "依据分级", "依据说明"]

# ============ A 机械项（全量） ============
rec("A机械", "形状=1,496行×26列＋表头26列唯一", f"{len(A)}×{len(HDR_A)}", len(A) == 1496 and len(HDR_A) == 26 and len(set(HDR_A)) == 26, "实测如列")
keys = [nk(r[col["数据库名"]], r[col["表名"]]) for r in A]
rec("A机械", "物理键(库,表原样拼写)唯一且==环节2全集双向相等", "1,496键",
    len(set(keys)) == 1496 and set(keys) == set(uni),
    f"唯一{len(set(keys))}/并集双向{'相等' if set(keys) == set(uni) else '不等'}")
spell_bad = sum(1 for r, k in zip(A, keys) if r[col["数据库名"]] != k[0] or r[col["表名"]] != k[1])
rec("A机械", "键拼写=环节2首见原样（含大小写并写5对不折叠）", "1,496行", spell_bad == 0, f"拼写不符{spell_bad}行")
cn_bad = sum(1 for r, k in zip(A, keys) if r[col["表中文名（环2口径）"]] != cn1[k])
rec("A机械", "表中文名（环2口径）==环节2该键首见非空值（源缺=空）", "1,496行", cn_bad == 0, f"不符{cn_bad}行，空值{sum(1 for k in keys if not cn1[k])}行（源缺留空合法）")
mand = [c for c in ("数据库名", "表名", "来源画像面", "终态画像权威面", "档位") if any(not r[col[c]] for r in A)]
p8_bad = sum(1 for r in A if any(not r[col[c]] for c in PROF8[:6]))
rowno_bad = sum(1 for r in A if not (r[col["主链画像行号"]] or r[col["扩范围画像行号"]] or r[col["C档重跑画像行号"]]))
rec("A机械", "必填零空值（键组/来源面/权威面/终态画像组6列/档位/≥1画像行号）", "1,496行",
    not mand and p8_bad == 0 and rowno_bad == 0,
    f"列空={mand or '无'}；画像组空行{p8_bad}；三行号全空行{rowno_bad}")

def bucket_of(k): return "A/B挂接" if k in AB else ("非业务排除" if k in XBUK else "C维持")
bkt_bad = [ (r[col["数据库名"]], r[col["表名"]], r[col["档位"]], bucket_of(k)) for r, k in zip(A, keys) if r[col["档位"]] != bucket_of(k)]
cnt = {b: sum(1 for r in A if r[col["档位"]] == b) for b in ("A/B挂接", "非业务排除", "C维持")}
rec("A机械", "档位=独立复算桶（④并集∪/两面排除∪/余C）且计数730/567/199互斥并集=1496", "1,496行",
    not bkt_bad and cnt == {"A/B挂接": 730, "非业务排除": 567, "C维持": 199},
    f"不符{len(bkt_bad)}行；计数{cnt['A/B挂接']}/{cnt['非业务排除']}/{cnt['C维持']}；④∩排除={len(AB & XBUK)}")
def face_of(k):
    if k in KR and k in CC: return "扩范围＋C档重跑重叠"
    if k in CC: return "C档重跑"
    if k in KR: return "扩范围"
    return "主链"
face_bad = sum(1 for r, k in zip(A, keys) if r[col["来源画像面"]] != face_of(k))
fcnt = {}
for r in A: fcnt[r[col["来源画像面"]]] = fcnt.get(r[col["来源画像面"]], 0) + 1
rec("A机械", "来源画像面=三面实测归属且计数593/172/726/5", "1,496行",
    face_bad == 0 and fcnt == {"主链": 593, "扩范围": 172, "扩范围＋C档重跑重叠": 726, "C档重跑": 5},
    f"不符{face_bad}；计数{fcnt}；593+898+731−726={593+898+731-726}")

def auth_of(k): return "C档重跑" if k in CC else ("扩范围" if k in KR else "主链")
auth_bad = sum(1 for r, k in zip(A, keys) if r[col["终态画像权威面"]] != auth_of(k))
rec("A机械", "权威面=V16/V17规则（重叠取C档重跑）全量复算", "1,496行", auth_bad == 0, f"不符{auth_bad}行（重叠726键全取C档重跑）")

# 转写保真（独立重读三面）
trans_bad = [ (k,) for r, k in zip(A, keys)
    if tuple(r[col[c]] for c in PROF8) != tuple(faces[r[col["终态画像权威面"]]][k][t] for t in ("sys","mod","bi","role","scene","nonbiz","grade","basis"))]
rec("A机械", "终态画像组八列逐格==权威面原值（独立重读对拍）", "1,496行", not trans_bad, f"不符{len(trans_bad)}行")

# 画像行号三列 == 各面CSV实际行号
rn_bad = 0
for r, k in zip(A, keys):
    for tag, c in (("主链", "主链画像行号"), ("扩范围", "扩范围画像行号"), ("C档重跑", "C档重跑画像行号")):
        v = r[col[c]]
        if v:
            if k not in faces[tag] or str(faces[tag][k]["row"]) != v: rn_bad += 1
        elif k in faces[tag]:
            rn_bad += 1
rec("A机械", "三面画像行号列（表头计1）==各面CSV实际行号，面内在册⇔行号非空", "1,496行×3列", rn_bad == 0, f"不符{rn_bad}格")

# 证据列条件非空
c23 = sum(1 for r in A if bool(r[col["C→A_B升级对照行号"]]) != (nk(r[col["数据库名"]], r[col["表名"]]) in upg))
c24 = sum(1 for r in A if bool(r[col["裁决辅助包行号"]]) != (nk(r[col["数据库名"]], r[col["表名"]]) in adj))
c17 = sum(1 for r in A if bool(r[col["④版本"]]) != (r[col["档位"]] == "A/B挂接"))
rec("A机械", "条件证据列恰量：升级行号恰233⇔升级键／辅助包行号恰378⇔挂起键／④版本⇔A/B挂接", "1,496行×3列",
    c23 == 0 and c24 == 0 and c17 == 0,
    f"升级非空={sum(1 for r in A if r[col['C→A_B升级对照行号']])}（bad{c23}）；辅助包={sum(1 for r in A if r[col['裁决辅助包行号']])}（bad{c24}）；④版本bad={c17}")

# 环节8判定面/两sheet行号列 与 ④版本+行号
h8_bad = sum(1 for r, k in zip(A, keys) if
    r[col["环节8判定面"]] != ("主链" if k in h8z else "") + ("＋" if k in h8z and k in h8c else "") + ("重跑" if k in h8c else ""))
s21_bad = sum(1 for r, k in zip(A, keys) if r[col["环节8主链_sheet:行号"]] != ";".join(h8z.get(k, [])))
s22_bad = sum(1 for r, k in zip(A, keys) if r[col["环节8重跑_sheet:行号"]] != ";".join(h8c.get(k, [])))
rec("A机械", "环节8判定面/主链sheet行号/重跑sheet行号==两xlsx四sheet实测", "1,496行×3列",
    h8_bad == 0 and s21_bad == 0 and s22_bad == 0, f"判定面bad{h8_bad}；主链bad{s21_bad}；重跑bad{s22_bad}")
d4v_bad = sum(1 for r, k in zip(A, keys) if k in d4 and
    set(filter(None, r[col["④版本"]].split(";"))) != {("v1.2段1" if v == "v1.2段" and k in upg else "v1.2段2" if v == "v1.2段" else v) for v, _, _ in d4[k]})
d4r_bad = sum(1 for r, k in zip(A, keys) if k in d4 and
    r[col["④表基本信息行号"]] != ";".join(str(n) for v, f_, n in sorted(
        [(("v1.2段1" if v == "v1.2段" and k in upg else "v1.2段2") if v == "v1.2段" else v, f_, n) for v, f_, n in d4[k]], key=lambda t: (t[0], t[2]))))
rec("A机械", "④版本/④表基本信息行号==三版④表基本信息实测（v1.2段1=升级233/段2=53）", "730行×2列",
    d4v_bad == 0 and d4r_bad == 0,
    f"④计数v1.0={d4_cnt['d4_v10']}/v1.1={d4_cnt['d4_v11']}/v1.2={d4_cnt['d4_v12']}；版本bad{d4v_bad}；行号bad{d4r_bad}")

# 物理行完整性：无内嵌换行（行号证据落点=物理行号无歧义）
with open(ART, "rb") as f:
    phys = f.read().count(b"\n")
rec("A机械", "物理行数==CSV逻辑行数（字段无内嵌换行，行号证据=物理行号）", "1497行",
    phys == len(ar), f"物理{phys}/逻辑{len(ar)}")

rec("A0独立取证", "工件md5与交付评论清单回读一致", "1件",
    md5f(open(ART, "rb").read()) == "942c93225184b181f90d2740cf844d45",
    "942c93225184b181f90d2740cf844d45")

# ============ B 语义深检（分层≥15%，seed=66可复现） ============
strata = {}
for i, (r, k) in enumerate(zip(A, keys)): strata.setdefault((r[col["来源画像面"]], r[col["档位"]]), []).append(i)
rng = random.Random(66)
target = ceil(len(A) * 0.15)
sample = []
for st, idxs in sorted(strata.items()):
    n = max(1, round(target * len(idxs) / len(A)))
    sample += rng.sample(idxs, min(n, len(idxs)))
sample = sorted(set(sample))
FNAME = {t: face_meta[t][0] for t in face_meta}
b_bad = []
for i in sample:
    r, k = A[i], keys[i]
    au, ok = r[col["终态画像权威面"]], True
    # 画像证据落点：文件名+行号 → 该行键一致＋八列一致
    ev = r[col["画像证据落点"]]
    fn, rn = ev.rsplit(":", 1)
    fr = faces[au][k]["row"]
    ok &= (fn == FNAME[au] and int(rn) == fr and tuple(r[col[c]] for c in PROF8) == tuple(faces[au][k][t] for t in ("sys","mod","bi","role","scene","nonbiz","grade","basis")))
    # 环节8两sheet指针逐个回源
    for c, mp in (("环节8主链_sheet:行号", h8z), ("环节8重跑_sheet:行号", h8c)):
        for pt in filter(None, r[col[c]].split(";")):
            sh, rowno = pt.split(":")
            hh, rr = sheet(P["h8_zl" if "主链" in c else "h8_cc"][0], sh)
            ok &= nk(str(rr[int(rowno) - 2][hh["库名"]] or ""), str(rr[int(rowno) - 2][hh["表名"]] or "")) == k
    # 升级行号 → h8_cc『C→A_B升级对照』该行键一致
    if r[col["C→A_B升级对照行号"]]:
        rr = hrows[int(r[col["C→A_B升级对照行号"]]) - 2]
        ok &= nk(str(rr[hu["库名"]] or ""), str(rr[hu["表名"]] or "")) == k
    # 辅助包行号 → csv该行键一致
    if r[col["裁决辅助包行号"]]:
        ok &= nk(da[int(r[col["裁决辅助包行号"]]) - 2][ha["库名"]], da[int(r[col["裁决辅助包行号"]]) - 2][ha["表名"]]) == k
    # ④证据落点逐个：文件#sheet:行号 → 该行键一致＋版本/行号列一致
    for pt in filter(None, r[col["④证据落点"]].split(";")):
        fname, rest = pt.split("#")
        sh, rowno = rest.split(":")
        pk = [v for v in ("d4_v10", "d4_v11", "d4_v12") if P[v][0].split("/")[-1] == fname][0]
        hh, rr = sheet(P[pk][0], sh)
        ok &= nk(str(rr[int(rowno) - 2][hh["数据库名"]] or ""), str(rr[int(rowno) - 2][hh["表名"]] or "")) == k
    ok &= r[col["档位"]] == bucket_of(k)
    DETAIL.append((i + 2, k[0], k[1], r[col["来源画像面"]], r[col["档位"]], au, "OK" if ok else "BAD"))
    if not ok: b_bad.append(f"{k[0]}.{k[1]}")
rec("B语义", f"分层抽检（面×档位{len(strata)}层，seed=66可复现）逐行回字段源：画像证据落点/环节8两sheet行号/升级对照行号/辅助包行号/④证据落点全部开件对行核键＋档位复算", f"{len(sample)}行(≥15%={target})",
    not b_bad, ("全部逐行命中字段源" if not b_bad else "不符：" + ";".join(b_bad[:8])))

# ============ C 全局一致性 ============
fam = {}
for k in uni: fam.setdefault((k[0].lower(), k[1].lower() if k[1] == k[1] else k[1]), [])
fam2 = {}
for k in uni: fam2.setdefault((k[0].lower(), k[1]), []).append(k)
case_fam = {g: ks for g, ks in fam2.items() if len(ks) > 1}
cf_ok = len(case_fam) == 5 and all(all(x[0] == "retail_nc" or x[0] == "RETAIL_NC" for x in ks) and len(ks) == 2 for ks in case_fam.values())
cf_rows = [(k, A[keys.index(k)][col["来源画像面"]], bucket_of(k)) for ks in case_fam.values() for k in ks]
cc_only = CC - KR - ZL
rec("C全局", "大小写同族恰5对（retail_nc/RETAIL_NC），双变体各自为互异物理键不折叠", f"{len(case_fam)}族",
    cf_ok and cc_only == {k for ks in case_fam.values() for k in ks if k[0].isupper()},
    "；".join(f"{k[0]}.{k[1]}[{f}/{b}]" for k, f, b in sorted(cf_rows)))
upg_cross = sum(1 for k, v in upg.items() if v["prof_row"] != str(faces["C档重跑"][k]["row"]))
rec("C全局", "升级对照自带『画像CSV行号』233/233==本表C档重跑画像行号（独立互证）", "233行", upg_cross == 0, f"全等{233 - upg_cross}/233")
diff_cnt = sum(1 for k in (KR & CC) if tuple(faces["扩范围"][k][t] for t in ("sys","mod","bi","role","scene","nonbiz")) != tuple(faces["C档重跑"][k][t] for t in ("sys","mod","bi","role","scene","nonbiz")))
rec("C全局", "V16/V17权威面实效：重叠726键中两面画像六列实质不同的键，其产物值全部取自C档重跑面", f"重叠726（其中两面不同{diff_cnt}键）",
    all(tuple(next(r for r, k2 in zip(A, keys) if k2 == k)[col[c]] for c in PROF8[:6]) == tuple(faces["C档重跑"][k][t] for t in ("sys","mod","bi","role","scene","nonbiz")) for k in (KR & CC)),
    f"两面不同{diff_cnt}键全数命中C档重跑值（如命中则规则实效非摆设）")
# 依据分级/依据说明 两列的权威面实效（重叠键两面该两列可不同）
gb_diff = [k for k in (KR & CC) if (faces["扩范围"][k]["grade"], faces["扩范围"][k]["basis"]) != (faces["C档重跑"][k]["grade"], faces["C档重跑"][k]["basis"])]
gb_bad = [k for k in gb_diff if (next(r for r, k2 in zip(A, keys) if k2 == k)[col["依据分级"]], next(r for r, k2 in zip(A, keys) if k2 == k)[col["依据说明"]]) != (faces["C档重跑"][k]["grade"], faces["C档重跑"][k]["basis"])]
rec("C全局", "V16/V17对依据分级/依据说明的实效：重叠键两面不同者产物全取C档重跑值", f"重叠726（两面不同{len(gb_diff)}键）",
    not gb_bad, f"不同{len(gb_diff)}键中取值≠C档重跑={len(gb_bad)}键")
low_ok = all(bucket_of(k) == "C维持" and k in KR and k not in CC for ks in case_fam.values() for k in ks if k[0] == k[0].lower())
rec("C全局", "小写变体5键（retail_nc.*）：仅扩范围在册且全落C维持桶（与交付留痕A28z一致）", "5键", low_ok,
    "；".join(f"{k[0]}.{k[1]}→{bucket_of(k)}" for ks in case_fam.values() for k in sorted(ks) if k[0] == k[0].lower()))
cm_ok = (ckx - set(upg) - XBUK) == {k for k in uni if bucket_of(k) == "C维持"}
rec("C全局", "C维持199==C档清单展开736−升级233−排除304（独立展开折叠明细复算）", "公式复算", cm_ok,
    f"{len(ck0)}+{len(ckx - ck0)}={len(ckx)}；{len(ckx)}−{len(ckx & set(upg))}−{len(ckx & XBUK)}={len(ckx - set(upg) - XBUK)}")
sysmap = {}
for r, k in zip(A, keys):
    if r[col["所属系统"]]: sysmap.setdefault((r[col["终态画像权威面"]], k[0]), set()).add(r[col["所属系统"]])
multi = {f"{t}|{d}": sorted(s) for (t, d), s in sysmap.items() if len(s) > 1}
obs("C全局", "同库系统归属巡检（权威面值，多系统库点名）", f"{len(sysmap)}库·面",
    ("全部单系统" if not multi else f"多系统库{len(multi)}个：" + ";".join(f"{k}={v}" for k, v in sorted(multi.items())[:6])))
h8c_cov = len(h8c) == 731 and set(h8c) == CC
rec("C全局", "环节8重跑四sheet键集==C档重跑画像键集731（终态判定面全覆盖）", "731键", h8c_cov, f"实测{len(h8c)}")
ab_cov = AB <= (set(h8z) | set(h8c))
rec("C全局", "④并集730⊆环节8两判定面并集（A/B判定皆有环节8落点）", "730键", ab_cov, "⊆成立" if ab_cov else "存在④键无环节8落点")

# ============ 落盘 ============
with open(REC, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["检查类别", "检查项", "覆盖量", "结论", "证据摘要"])
    w.writerows(RESULTS)
    w.writerow([])
    w.writerow([f"B分层抽检明细（{len(sample)}行＝{len(sample)/len(A)*100:.1f}%，seed=66可复现）"])
    w.writerow(["产物CSV行号", "数据库名", "表名", "来源画像面", "档位", "终态权威面", "逐行回源核键"])
    w.writerows(DETAIL)
    w.writerow([])
    w.writerow(["合计", f"{len(RESULTS)}项", f"PASS={sum(1 for r in RESULTS if r[3]=='PASS')}", f"FAIL={fatal}", "留痕=" + str(sum(1 for r in RESULTS if r[3]=='留痕'))])
print(f"QC记录: {REC}")
print(f"断言{len(RESULTS)}项 PASS={len(RESULTS)-fatal- sum(1 for r in RESULTS if r[3]=='留痕')} 留痕={sum(1 for r in RESULTS if r[3]=='留痕')} FAIL={fatal}；B抽检{len(sample)}行({len(sample)/len(A)*100:.1f}%)")
sys.exit(1 if fatal else 0)
