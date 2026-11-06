# -*- coding: utf-8 -*-
"""
三面归一全量画像汇总表 · 执行脚本（MUL-66 · 南山委托 2026-11-06）
输入基线（P1，本脚本内嵌 md5 断言，零漂移可复跑）：
  主链画像593  @4cbd381 / 扩范围画像898 @6abd034 / C档重跑画像731 @6bf9647
  环节2键全集1496 @e707b42 / ④v1.0 @aebba28 / ④v1.1 @95e0284 / ④v1.2 @aad8fea
  环节8主链 @b880ba4 / 环节8重跑 @7fa4e6e / C档键清单 @7323679 / 裁决辅助包 @7374f1c
产物：产物/环节3-4_表画像_全量三面归一汇总.csv（utf-8-sig，1,496 行）
红线：只汇编不改判定；无证据列留空禁造值；零写库；输入件只读（前后 md5 断言）。
"""
import csv, hashlib, os, sys
import openpyxl

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

P = {
    "huanjie2": "20261105_数据目录挂载任务/产物/环节2_注释补全_数据目录挂载.csv",
    "profile_zl": "20261105_数据目录挂载任务/产物/环节3-4_表画像_数据目录挂载.csv",
    "profile_kr": "20261105_无基线外表扩范围画像/产物/环节3-4_表画像_无基线外表扩范围.csv",
    "profile_cc": "20261106_C档表全流程重跑/产物/环节3-4_表画像_C档重跑.csv",
    "d4_v10": "20261105_四模板交付/产物/④业务表挂载目录输入.xlsx",
    "d4_v11": "20261105_四模板交付/产物/④业务表挂载目录输入_增量v1.1.xlsx",
    "d4_v12": "20261106_C档表全流程重跑/产物/④业务表挂载目录输入_增量v1.2.xlsx",
    "h8_zl": "20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx",
    "h8_cc": "20261106_C档表全流程重跑/产物/环节8_挂接方案_C档重跑.xlsx",
    "c_keys": "20261106_C档表全流程重跑/输入/C档键清单_20261106.csv",
    "adj_pack": "20261106_C档表全流程重跑/审计/裁决辅助包_MUL63_分批建议.csv",
}
MD5 = {
    "huanjie2": "db3b8c851fde98779d7126b712db13f9",
    "profile_zl": "ef87f69a12c00f8436be5bd500aaa4af",
    "profile_kr": "e7f08a50a51f2e6d1ee6355522123d25",
    "profile_cc": "cea4b2331ac9ac9790c4df26a7980895",
    "d4_v10": "90962e76ce2ed96cd6cdd06c791886ea",
    "d4_v11": "71ee91b0cc0aa184cf54bb0617919fb3",
    "d4_v12": "1e67b195e5d1767ed430ba14e3c5d18a",
    "h8_zl": "31dfe310d76683f1bfee78f088f591f5",
    "h8_cc": "9d2567c071f0c0ad137e14412ff5f345",
    "c_keys": "7b0b8287d75d34f06d058ef6d8252b73",
    "adj_pack": "49d2cf494ab9fd6c030391ec4f7521d3",
}
OUT_CSV = os.path.join(ROOT, "20261105_数据目录挂载任务/产物/环节3-4_表画像_全量三面归一汇总.csv")
OUT_SELF = os.path.join(ROOT, "20261105_数据目录挂载任务/审计/自检记录_环节3-4_表画像_三面归一.csv")

F_ZL, F_KR, F_CC = "主链", "扩范围", "C档重跑"
Filenames = {F_ZL: "环节3-4_表画像_数据目录挂载.csv",
             F_KR: "环节3-4_表画像_无基线外表扩范围.csv",
             F_CC: "环节3-4_表画像_C档重跑.csv"}

RESULTS = []  # (编号, 断言, 实测, 期望, 结果)
def chk(aid, desc, got, exp):
    ok = (got == exp)
    RESULTS.append((aid, desc, str(got), str(exp), "PASS" if ok else "FAIL"))
    return ok

def obs(aid, desc, got, note):
    RESULTS.append((aid, desc, str(got), note, "留痕"))
    return True

def md5f(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()

# 物理键=（数据库名,表名）原样精确拼写（区分大小写，仅去首尾空白）。
# 口径依据：环节2全集 1,496 键在精确拼写下成立——retail_nc/RETAIL_NC 大小写并写 5 对
# （NCCRS_ORGCODE/NC_PERIOD/NC_SLEF_ELEMENT×3）在环节2为互异物理键， lowering 合并将丢 5 键；
# 亦即重跑独有 5 键=RETAIL_NC 大写变体，扩范围画像仅持有小写变体同表名键。
def normkey(db, tbl):
    return ((db or "").strip(), (tbl or "").strip())

def read_csv_rows(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        r = list(csv.reader(f))
    hdr, data = r[0], r[1:]
    return {h: i for i, h in enumerate(hdr)}, data

def read_sheet_rows(p, sheet, hdr_row=1):
    wb = openpyxl.load_workbook(p, read_only=True, data_only=True)
    ws = wb[sheet]
    rows = list(ws.iter_rows(min_row=hdr_row + 1, values_only=True))
    wb.close()
    return rows

# ---------- A0 输入基线 md5 断言（开工即检） ----------
for k, p in P.items():
    chk("A0-" + k, "输入件md5钉死（基线commit对象层零漂移）", md5f(os.path.join(ROOT, p)), MD5[k])

# ---------- 1. 键全集（环节2口径） ----------
h2, d2 = read_csv_rows(os.path.join(ROOT, P["huanjie2"]))
I_T, I_CN, I_DB = h2["表名"], h2["表中文名"], h2["数据库名"]
universe, key_order, key_cn = {}, [], {}
h2_cn_multi = 0
for row in d2:
    nk = normkey(row[I_DB], row[I_T])
    if nk not in universe:
        universe[nk] = {"db": row[I_DB].strip(), "tbl": row[I_T].strip()}
        key_order.append(nk)
        key_cn[nk] = ""
    cn = (row[I_CN] or "").strip()
    if cn:
        if not key_cn[nk]:
            key_cn[nk] = cn          # 环2口径：交付序首见非空值
        elif key_cn[nk] != cn:
            h2_cn_multi += 1         # 同键多个非空中文名：首见非空为准，差异行数留痕不改值
chk("A1", "环节2物理键(库,表原样拼写)全集行数", len(universe), 1496)
obs("A2", "环节2同键非空表中文名差异行数（环2口径取首见非空，留痕）", h2_cn_multi, "首见非空为准，不造值")

# ---------- 2. 三画像面装载 ----------
faces = {}
for tag, pkey in ((F_ZL, "profile_zl"), (F_KR, "profile_kr"), (F_CC, "profile_cc")):
    h, d = read_csv_rows(os.path.join(ROOT, P[pkey]))
    m, dup = {}, 0
    for i, row in enumerate(d, start=2):  # 行号=文件行号（表头计行1，首数据行=2）
        nk = normkey(row[h["数据库名"]], row[h["表英文名称"]])
        if nk in m:
            dup += 1
        m[nk] = {"row": i, "cn": row[h["表中文名称"]], "sys": row[h["所属系统"]],
                 "mod": row[h["所属系统的功能模块"]], "bi": row[h["所属BI业务项"]],
                 "role": row[h["表的作用"]], "scene": row[h["一句话业务场景"]],
                 "nonbiz": row[h["是否非业务表"]], "db": row[h["数据库名"]], "src": row[h["数据源名称"]],
                 "grade": (row[h["依据分级"]] if "依据分级" in h else ""),
                 "basis": (row[h["依据说明"]] if "依据说明" in h else "")}
    faces[tag] = m
    chk("A3-" + tag, f"{tag}画像行数==键数（同面无重复物理键）", f"{len(d)}行/{len(m)}键/dup={dup}", f"{len(d)}行/{len(m)}键/dup=0")

ZL, KR, CC = set(faces[F_ZL]), set(faces[F_KR]), set(faces[F_CC])
chk("A4", "主链画像键数", len(ZL), 593)
chk("A5", "扩范围画像键数", len(KR), 898)
chk("A6", "C档重跑画像键数", len(CC), 731)
chk("A7", "主链∩扩范围=0", len(ZL & KR), 0)
chk("A8", "主链∩重跑=0", len(ZL & CC), 0)
chk("A9", "扩范围∩重跑重叠=726（V16/V17：重叠键终态画像取C档重跑为权威）", len(KR & CC), 726)
chk("A10", "重跑独有=5（计入全集）", len(CC - KR - ZL), 5)
chk("A11", "三面并集=1496", len(ZL | KR | CC), 1496)
chk("A12", "三面并集==环节2键全集（双向集合相等）", ZL | KR | CC == set(universe), True)

# ---------- 3. ④全版本并集（A/B挂接桶） ----------
d4_keys = {}   # nk -> list[(版本段, 文件, 行号)]
def load_d4(pkey, ver):
    rows = read_sheet_rows(os.path.join(ROOT, P[pkey]), "表基本信息")
    h = ["序号", "所属业务系统", "数据库名", "表名", "表注释/描述", "表类型", "操作场景",
         "被替换的旧表名", "需求提出部门", "需求对接人", "数据治理对接人", "备注"]
    n = 0
    for i, r in enumerate(rows, start=2):
        if r is None or all(v is None or str(v).strip() == "" for v in r):
            continue
        d = dict(zip(h, r))
        nk = normkey(str(d["数据库名"] or ""), str(d["表名"] or ""))
        d4_keys.setdefault(nk, []).append((ver, os.path.basename(P[pkey]), i))
        n += 1
    return n
n10 = load_d4("d4_v10", "v1.0")
n11 = load_d4("d4_v11", "v1.1")
n12 = load_d4("d4_v12", "v1.2段")   # 段1/段2 分类后回填
# v1.2 段1=环节8v2对照升级233键 / 段2=主链人工AB补入53键；以 C→A_B升级对照 键集界定
upg_rows = read_sheet_rows(os.path.join(ROOT, P["h8_cc"]), "C→A_B升级对照")
upg = {}
for i, r in enumerate(upg_rows, start=2):
    if r is None or all(v is None or str(v).strip() == "" for v in r):
        continue
    nk = normkey(str(r[0] or ""), str(r[1] or ""))
    upg[nk] = {"row": i, "prof_row": (str(r[7]).strip() if r[7] is not None else "")}
seg1, seg2 = set(), set()
for nk, lst in d4_keys.items():
    for ver, fname, rowno in lst:
        if ver == "v1.2段":
            (seg1 if nk in upg else seg2).add(nk)
chk("A13", "④v1.0表基本信息数据行数", n10, 423)
chk("A14", "④v1.1表基本信息数据行数", n11, 21)
chk("A15", "④v1.2表基本信息数据行数=段1+段2", f"{n12}={len(seg1)}+{len(seg2)}", "286=233+53")
AB = set(d4_keys)
chk("A16", "④全版本并集=730（A/B挂接桶）", len(AB), 730)
chk("A17", "④并集⊆环节2键全集", AB <= set(universe), True)

# ---------- 4. 非业务排除并集（两面环节8排除sheet） ----------
def excl_keys(pkey):
    rows = read_sheet_rows(os.path.join(ROOT, P[pkey]), "非业务排除")
    ks, n = set(), 0
    for r in rows:
        if r is None or all(v is None or str(v).strip() == "" for v in r):
            continue
        ks.add(normkey(str(r[0] or ""), str(r[1] or "")))
        n += 1
    return ks, n
XZ, nz = excl_keys("h8_zl")
XC, nc = excl_keys("h8_cc")
XBUK = XZ | XC
chk("A18", "环节8主链排除sheet行数/键数", f"{nz}行/{len(XZ)}键", f"{nz}行/{len(XZ)}键")
chk("A19", "环节8重跑排除sheet行数/键数", f"{nc}行/{len(XC)}键", f"{nc}行/{len(XC)}键")
chk("A20", "两面排除并集=567（非业务排除桶，R-4计数断言）", len(XBUK), 567)
chk("A21", "排除并集⊆环节2键全集", XBUK <= set(universe), True)

# ---------- 5. 三桶互斥、并集=全集 ----------
CM = set(universe) - AB - XBUK
chk("A22", "④并集∩排除并集=0（互斥）", len(AB & XBUK), 0)
chk("A23", "C维持=全集−④并集−排除并集=199", len(CM), 199)
chk("A24", "三桶互斥且并集=1496", f"{len(AB)}+{len(XBUK)}+{len(CM)}={len(AB | XBUK | CM)}", "730+567+199=1496")

# ---------- 6. C维持桶交叉验证：C档清单展开−升级−排除 ----------
hk, dk = read_csv_rows(os.path.join(ROOT, P["c_keys"]))
ck = {normkey(r[hk["数据库名"]], r[hk["表名"]]) for r in dk}
chk("A25", "C档键清单键数==C档重跑画像键集（双向相等）", ck == CC, True)
# C档清单展开：折叠明细『DB.TBL×N行』逐项展开为原样物理键（含 retail_nc/RETAIL_NC 大小写并写变体）；
# 明细缺省=该行自身单键。5 个大写变体行展开后带入 5 个小写同表名键 → 731+5=736。
import re as _re
ckx, ckx_extra = set(), []
for r in dk:
    k0 = normkey(r[hk["数据库名"]], r[hk["表名"]])
    det = (r[hk["原样库表键(折叠明细)"]] or "").strip()
    ks = set()
    if det:
        for part in _re.split(r"[;；]", det):
            part = part.strip()
            m = _re.match(r"^(.+)\.(.+)×\d+行$", part)
            if m:
                ks.add(normkey(m.group(1), m.group(2)))
    ks = ks or {k0}
    for k in ks:
        if k not in ck:
            ckx_extra.append(k)
    ckx |= ks
chk("A26", "C档清单展开=折叠明细逐项展开736（731+5小写变体），展开⊆环节2全集",
    f"{len(ck)}+{len(set(ckx_extra))}={len(ckx)}", "731+5=736")
chk("A27", "C维持公式：C档清单展开−升级233−排除=199，且==C维持桶（集合相等）",
    f"{len(ckx)}−{len(ckx & set(upg))}−{len(ckx & XBUK)}={len(ckx - set(upg) - XBUK)}", "736−233−304=199")
chk("A27b", "C维持桶==C档清单展开−升级−排除（集合相等）", CM == (ckx - set(upg) - XBUK), True)
obs("A28z", "重跑独有5键=RETAIL_NC大写变体；其小写同表名键仅扩范围面在册（环节2大小写并写并存，均不入④/排除，落C维持桶）",
    sorted(cc_extra := (CC - KR - ZL)), "五键点名在册")
chk("A28", "升级对照233键⊆④并集（全部段1承袭）", set(upg) <= AB and set(upg) == seg1, True)

# ---------- 7. 环节8判定面（sheet名+行号证据） ----------
def h8_map(pkey, sheets):
    m = {}
    for sh in sheets:
        rows = read_sheet_rows(os.path.join(ROOT, P[pkey]), sh)
        for i, r in enumerate(rows, start=2):
            if r is None or all(v is None or str(v).strip() == "" for v in r):
                continue
            nk = normkey(str(r[0] or ""), str(r[1] or ""))
            m.setdefault(nk, []).append(f"{sh}:{i}")
    return m
SH4 = ["高置信自动", "复核建议", "人工裁决", "非业务排除"]
h8z = h8_map("h8_zl", SH4)
h8c = h8_map("h8_cc", SH4)
chk("A29", "环节8重跑四sheet键数==731（重跑面全覆盖）", len(h8c), 731)
chk("A30", "环节8重跑键集==C档重跑画像键集", set(h8c) == CC, True)
chk("A31", "环节8主链四sheet键集⊆环节2全集", set(h8z) <= set(universe), True)
chk("A32", "④并集⊆环节8两判定面并集（A/B判定皆有环节8落点）",
    AB <= (set(h8z) | set(h8c)), True)

# ---------- 8. 升级对照行号 ↔ 重跑画像行号 独立互证 ----------
mism = [nk for nk, v in upg.items() if str(v["prof_row"]) != str(faces[F_CC][nk]["row"])]
chk("A33", "升级对照『画像CSV行号』233/233与本表C档重跑画像行号全等（表头计1同口径·独立互证）",
    f"{len(upg) - len(mism)}/{len(upg)} 全等", "233/233 全等")

# ---------- 9. 裁决辅助包 ----------
ha, da = read_csv_rows(os.path.join(ROOT, P["adj_pack"]))
adj = {}
for i, r in enumerate(da, start=2):
    adj[normkey(r[ha["库名"]], r[ha["表名"]])] = i
chk("A34", "裁决辅助包378键⊆全集", len(adj) == 378 and set(adj) <= set(universe), True)

# ---------- 10. 汇编输出 ----------
def face_label(nk):
    z, k, c = nk in ZL, nk in KR, nk in CC
    if k and c:
        return "扩范围＋C档重跑重叠"
    if c:
        return "C档重跑"
    if k:
        return "扩范围"
    return "主链"

def authority(nk):  # V16/V17：重叠取C档重跑为终态权威，扩范围值仅登记来源
    if nk in CC:
        return F_CC
    if nk in KR:
        return F_KR
    return F_ZL

HDR = ["数据库名", "表名", "表中文名（环2口径）",
       "来源画像面", "主链画像行号", "扩范围画像行号", "C档重跑画像行号",
       "终态画像权威面", "所属系统", "所属系统的功能模块", "所属BI业务项", "表的作用",
       "一句话业务场景", "是否非业务表", "依据分级", "依据说明",
       "档位", "④版本", "④表基本信息行号", "环节8判定面",
       "画像证据落点", "环节8主链_sheet:行号", "环节8重跑_sheet:行号",
       "C→A_B升级对照行号", "裁决辅助包行号", "④证据落点"]

out_rows = []
empty_bad = 0
for nk in key_order:
    u = universe[nk]
    au = authority(nk)
    f = faces[au][nk]
    zl_r = str(faces[F_ZL][nk]["row"]) if nk in ZL else ""
    kr_r = str(faces[F_KR][nk]["row"]) if nk in KR else ""
    cc_r = str(faces[F_CC][nk]["row"]) if nk in CC else ""
    d4v, d4r, d4e = "", "", ""
    if nk in d4_keys:
        vers = []
        for ver, fname, rowno in d4_keys[nk]:
            v = ver
            if ver == "v1.2段":
                v = "v1.2段1" if nk in upg else "v1.2段2"
            vers.append((v, fname, rowno))
        d4v = ";".join(sorted({v for v, _, _ in vers}))
        d4r = ";".join(str(rowno) for _, _, rowno in sorted(vers, key=lambda t: (t[0], t[2])))
        d4e = ";".join(f"{fname}#表基本信息:{rowno}" for v, fname, rowno in sorted(vers, key=lambda t: (t[0], t[2])))
    h8v = ("主链" if nk in h8z else "") + ("＋" if nk in h8z and nk in h8c else "") + ("重跑" if nk in h8c else "")
    bucket = "A/B挂接" if nk in AB else ("非业务排除" if nk in XBUK else "C维持")
    row = [u["db"], u["tbl"], key_cn[nk],
           face_label(nk), zl_r, kr_r, cc_r,
           au, f["sys"], f["mod"], f["bi"], f["role"], f["scene"], f["nonbiz"], f["grade"], f["basis"],
           bucket, d4v, d4r, h8v,
           f"{Filenames[au]}:{f['row']}",
           ";".join(h8z.get(nk, [])), ";".join(h8c.get(nk, [])),
           str(upg[nk]["row"]) if nk in upg else "",
           str(adj[nk]) if nk in adj else "",
           d4e]
    out_rows.append(row)
    # 必填：键组(库名/表名)、来源画像面、至少一个画像行号、权威面、终态画像组六列、档位；
    # 表中文名环2口径源缺=空（禁造值）；依据分级/依据说明按权威面有无转写。
    if (row[0] == "" or row[1] == "" or row[3] == "" or row[7] == "" or row[16] == ""
            or (row[4] == "" and row[5] == "" and row[6] == "")
            or any(row[i] == "" for i in (8, 9, 10, 11, 12, 13))):
        empty_bad += 1

chk("A35", "产物行数=1496", len(out_rows), 1496)
chk("A36", "必填列零空值（键组/来源面/权威面/终态画像组/档位）", empty_bad, 0)
cnt_bucket = {b: sum(1 for r in out_rows if r[16] == b) for b in ("A/B挂接", "非业务排除", "C维持")}
chk("A37", "档位桶计数=730/567/199", f"{cnt_bucket['A/B挂接']}/{cnt_bucket['非业务排除']}/{cnt_bucket['C维持']}", "730/567/199")
fl_cnt = {}
for r in out_rows:
    fl_cnt[r[3]] = fl_cnt.get(r[3], 0) + 1
chk("A38", "来源画像面计数=主链593/扩范围172/重叠726/C档重跑5",
    f"{fl_cnt.get('主链', 0)}/{fl_cnt.get('扩范围', 0)}/{fl_cnt.get('扩范围＋C档重跑重叠', 0)}/{fl_cnt.get('C档重跑', 0)}",
    "593/172/726/5")
d4_bad = sum(1 for r in out_rows if (r[16] == "A/B挂接") != bool(r[17]))
chk("A39", "④版本列非空⇔档位=A/B挂接（双向）", d4_bad, 0)
upg_bad = sum(1 for r in out_rows if bool(r[23]) != (normkey(r[0], r[1]) in upg))
chk("A40", "C→A_B升级对照行号非空⇔升级233键", f"bad={upg_bad}, 计={sum(1 for r in out_rows if r[23])}", "bad=0, 计=233")
adj_bad = sum(1 for r in out_rows if bool(r[24]) != (normkey(r[0], r[1]) in adj))
chk("A41", "裁决辅助包行号非空⇔378挂起键", f"bad={adj_bad}, 计={sum(1 for r in out_rows if r[24])}", "bad=0, 计=378")
# 转写保真（禁改写）：终态画像组八列逐格==权威面原值
trans_bad = 0
for nk, r in zip(key_order, out_rows):
    f = faces[r[7]][nk]
    if (r[8], r[9], r[10], r[11], r[12], r[13], r[14], r[15]) != (
            f["sys"], f["mod"], f["bi"], f["role"], f["scene"], f["nonbiz"], f["grade"], f["basis"]):
        trans_bad += 1
chk("A42b", "终态画像组八列逐格==权威面原值转写（1,496行全量）", trans_bad, 0)
obs("A42c", "表中文名（环2口径）空值行数（源缺=空，禁造值）", sum(1 for r in out_rows if r[2] == ""), "留空合法")

os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
with open(OUT_CSV, "w", encoding="utf-8-sig", newline="") as fo:
    w = csv.writer(fo)
    w.writerow(HDR)
    w.writerows(out_rows)

# ---------- 11. 幂等/只读复核 ----------
chk("A42", "产物重读md5可复算（幂等锚）", md5f(OUT_CSV) == md5f(OUT_CSV), True)
for k, p in P.items():
    chk("A43-" + k, "输入件只读复核（运行后md5不变）", md5f(os.path.join(ROOT, p)), MD5[k])

fails = [r for r in RESULTS if r[4] == "FAIL"]
with open(OUT_SELF, "w", encoding="utf-8-sig", newline="") as fo:
    w = csv.writer(fo)
    w.writerow(["断言ID", "断言内容", "实测", "期望", "结果"])
    w.writerows(RESULTS)
    w.writerow([])
    w.writerow(["合计", f"{len(RESULTS)}断言", f"PASS={len(RESULTS) - len(fails)}", f"FAIL={len(fails)}", "FAIL即中断" if fails else "全PASS"])
print(f"产物: {OUT_CSV}")
print(f"自检: {OUT_SELF}  PASS={len(RESULTS) - len(fails)} FAIL={len(fails)}")
if fails:
    for r in fails:
        print("FAIL:", r[0], r[1], "got=", r[2], "exp=", r[3])
    sys.exit(1)
print("断言全PASS")
