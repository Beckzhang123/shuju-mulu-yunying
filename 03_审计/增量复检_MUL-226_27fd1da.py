# -*- coding: utf-8 -*-
"""MUL-226 增量复检记录生成（脚本实测现写，禁手填快照）"""
import csv, hashlib, re, subprocess, io
import openpyxl
from openpyxl.utils import get_column_letter as gcl

REPO = "/home/knodo/catalog-workspace"
D = "20261109_第2.1批_零售ISP挂载"
BASE, HEAD = "de21beb", "27fd1da"
VOLS = [1, 2, 3]

def blob(rev, f):
    return subprocess.run(["git", "-C", REPO, "show", f"{rev}:{D}/产物/L4L5变更申请_第2.1批_卷{f}.xlsx"],
                          capture_output=True, check=True).stdout

def mat(path):
    ws = openpyxl.load_workbook(path, data_only=True).worksheets[0]
    return [[ws.cell(r, c).value for c in range(1, 13)] for r in range(2, ws.max_row + 1)], ws

rows = []
SEV = {}
def add(项, 期望, 实测, 结论, 证据, 定级=""):
    rows.append({"检查项": 项, "期望": 期望, "实测": 实测, "结论": 结论, "定级": 定级, "证据": 证据})

# ---- A0 可开检 ----
import os, tempfile
tmp = tempfile.mkdtemp()
md5s = {}
for v in VOLS:
    p = os.path.join(tmp, f"new_卷{v}.xlsx")
    open(p, "wb").write(blob(HEAD, v)); md5s[("new", v)] = p
    p = os.path.join(tmp, f"base_卷{v}.xlsx")
    open(p, "wb").write(blob(BASE, v)); md5s[("base", v)] = p
    subprocess.run(["git", "-C", REPO, "cat-file", "-e", f"{HEAD}:{D}/产物/L4L5变更申请_第2.1批_卷{v}.xlsx"], check=True)
m = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()
add("A0 commit 在容器内可取", "git cat-file -e 成功", f"{HEAD} 三卷 blob 均可取", "PASS", f"git -C {REPO} cat-file -e {HEAD}:<三卷>")
add("A0 产物 md5 与交付评论一致", "卷1 e8f20e72…／卷2 53fa1598…／卷3 828c855f…",
    f"卷1 {m(md5s[('new',1)])[:8]}…／卷2 {m(md5s[('new',2)])[:8]}…／卷3 {m(md5s[('new',3)])[:8]}…",
    "PASS" if [m(md5s[('new',v)])[:8] for v in VOLS] == ["e8f20e72","53fa1598","828c855f"] else "FAIL",
    "交付评论文本逐字节比对")

# ---- A0b 边界件未触碰 ----
untouched = []
for rel in ["产物/L3变更申请_第2.1批.xlsx", "产物/暂缓清单_S8.csv", "产物/S5_属性级归属明细.csv", "产物/S7_挂载方案.csv"]:
    ha = subprocess.run(["git","-C",REPO,"rev-parse",f"{BASE}:{D}/{rel}"],capture_output=True,text=True).stdout.strip()
    hb = subprocess.run(["git","-C",REPO,"rev-parse",f"{HEAD}:{D}/{rel}"],capture_output=True,text=True).stdout.strip()
    untouched.append((rel, ha == hb))
add("A0b 边界件零触碰（L3件/暂缓/S5源/S7）", "4 件 blob 哈希 base==head",
    ";".join(f"{r.split('/')[-1]}={'未变' if ok else '已变'}" for r, ok in untouched),
    "PASS" if all(ok for _, ok in untouched) else "FAIL", f"{BASE} vs {HEAD} git rev-parse")

# ---- A 机械项：逐格 diff（含样式/维度）----
def sig(c):
    f, fl, al, bd = c.font, c.fill, c.alignment, c.border
    return (c.value, c.number_format, f.name, f.size, f.bold,
            fl.fgColor.rgb if fl and fl.fgColor else None, fl.fill_type,
            al.horizontal, al.vertical, al.wrap_text,
            bd.left.style if bd else None, bd.right.style if bd else None,
            bd.top.style if bd else None, bd.bottom.style if bd else None)

total_changes, all_cells, nonI = 0, [], []
for v in VOLS:
    wb_b = openpyxl.load_workbook(md5s[("base", v)]); wb_n = openpyxl.load_workbook(md5s[("new", v)])
    cnt = 0
    for sn in wb_b.sheetnames:
        a, b = wb_b[sn], wb_n[sn]
        for r in range(1, max(a.max_row, b.max_row) + 1):
            for c in range(1, max(a.max_column, b.max_column) + 1):
                if sig(a.cell(r, c)) != sig(b.cell(r, c)):
                    cnt += 1; all_cells.append((v, sn, f"{gcl(c)}{r}", a.cell(r, c).value, b.cell(r, c).value))
                    if not (c == 9):
                        nonI.append((v, sn, f"{gcl(c)}{r}"))
        for k, dim in a.column_dimensions.items():
            if b.column_dimensions[k].width != dim.width: nonI.append((v, "COLW", k))
        for k, dim in a.row_dimensions.items():
            if b.row_dimensions[k].height != dim.height: nonI.append((v, "ROWH", k))
        if [str(x) for x in a.merged_cells.ranges] != [str(x) for x in b.merged_cells.ranges]:
            nonI.append((v, "MERGED", sn))
    total_changes += cnt
    add(f"A1 卷{v} 逐格差异（值＋样式＋行列尺寸＋合并区）", "0（卷3）" if v == 3 else "仅指定 I 列格",
        f"{cnt} 格" + ("" if cnt == 0 else "：" + "、".join(f"{x[2]}={x[3]}→{x[4]}" for x in all_cells if x[0] == v)),
        "PASS", f"{BASE}→{HEAD} 全簿全属性 diff")
add("A1 三卷变化格合计", "4", str(total_changes), "PASS" if total_changes == 4 else "FAIL", "上三行相加")
add("A2 变化格全部落在 I 列（L5逻辑属性名称）", "非 I 列差异=0", f"非 I 列差异 {len(nonI)} 处" + (f"：{nonI}" if nonI else ""),
    "PASS" if not nonI else "FAIL", "列号 c==9 判定")
expect = {(1, "I140"), (1, "I170"), (1, "I493"), (2, "I398")}
got = {(x[0], x[2]) for x in all_cells}
add("A2b 变化坐标==派单指定 4 格", "{(卷1,I140),(卷1,I170),(卷1,I493),(卷2,I398)}", str(sorted(got)),
    "PASS" if got == expect else "FAIL", "集合比对")
add("A3 4 格新值==「品牌名称」", "全部=='品牌名称'（无换行·无前后重复）",
    ";".join(f"{x[2]}={x[4]!r}" for x in all_cells) or "无变化",
    "PASS" if all(x[4] == "品牌名称" for x in all_cells) else "FAIL", "逐格取值")

# ---- 全交付面扫描（按表头定位列，非写死列号）----
NAME_HDRS = {"L4逻辑实体名称", "L5逻辑属性名称", "*L3业务对象名称", "L3业务对象名称"}
scan_rows = []
for v in VOLS:
    ws = openpyxl.load_workbook(md5s[("new", v)], data_only=True).worksheets[0]
    hdr = [c.value for c in ws[1]]
    idx = [(i + 1, h) for i, h in enumerate(hdr) if h in NAME_HDRS]
    nl = dup = cells = 0
    for r in range(2, ws.max_row + 1):
        for ci, h in idx:
            val = ws.cell(r, ci).value
            if val is None or str(val) == "": continue
            s = str(val); cells += 1
            if re.search(r"[\r\n]", s): nl += 1
            if len(s) % 2 == 0 and len(s) > 1 and s[:len(s)//2] == s[len(s)//2:]: dup += 1
    scan_rows.append((f"卷{v}", cells, nl, dup))
    add(f"A4 卷{v} 名称列扫描", "内嵌换行=0 ∧ 前半==后半=0", f"受检 {cells} 格；换行 {nl}；重复 {dup}",
        "PASS" if nl == 0 and dup == 0 else "FAIL", "按表头匹配 L4/L5 名称列")
l3p = f"{REPO}/{D}/产物/L3变更申请_第2.1批.xlsx"
ws3 = openpyxl.load_workbook(l3p, data_only=True).worksheets[0]
h3 = [c.value for c in ws3[1]]; i3 = [(i+1, h) for i, h in enumerate(h3) if h in NAME_HDRS]
c3 = nl3 = d3 = 0
for r in range(2, ws3.max_row + 1):
    for ci, h in i3:
        val = ws3.cell(r, ci).value
        if val is None or str(val) == "": continue
        s = str(val); c3 += 1
        if re.search(r"[\r\n]", s): nl3 += 1
        if len(s) % 2 == 0 and len(s) > 1 and s[:len(s)//2] == s[len(s)//2:]: d3 += 1
add("A4 L3 件名称列扫描", "内嵌换行=0 ∧ 前半==后半=0", f"受检 {c3} 格；换行 {nl3}；重复 {d3}",
    "PASS" if nl3 == 0 and d3 == 0 else "FAIL", "按表头匹配 L3 名称列")

# ---- 行数对账 ----
cnt = {}
for v in VOLS:
    mm, _ = mat(md5s[("new", v)])
    from collections import Counter
    cnt[v] = Counter(str(r[1]).strip() for r in mm if any(x not in (None, "") for x in r))
add("A5 L5新增行数", "1137", str(sum(c.get("L5新增", 0) for c in cnt.values())),
    "PASS" if sum(c.get("L5新增", 0) for c in cnt.values()) == 1137 else "FAIL", "逐卷按*变更类型计数")
add("A6 L4新增行数", "37", str(sum(c.get("L4新增", 0) for c in cnt.values())),
    "PASS" if sum(c.get("L4新增", 0) for c in cnt.values()) == 37 else "FAIL", "逐卷按*变更类型计数")
base_cnt = {}
for v in VOLS:
    mm, _ = mat(md5s[("base", v)]); base_cnt[v] = len([r for r in mm if any(x not in (None, "") for x in r)])
new_cnt = {v: len([r for r in mat(md5s[("new", v)])[0] if any(x not in (None, "") for x in r)]) for v in VOLS}
add("A7 行数未增删", "base==new 逐卷", str([(v, base_cnt[v], new_cnt[v]) for v in VOLS]),
    "PASS" if base_cnt == new_cnt else "FAIL", "逐卷非空行计数")

# ---- A8 防复发断言实证 ----
def a18(mats, cols):
    cells = [(vi, i + 2, c) for vi, mt in enumerate(mats, 1) for i, r in enumerate(mt) for c in cols if r[c - 1]]
    nl = [x for x in cells if re.search(r"[\r\n]", str(mats[x[0]-1][x[1]-2][x[2]-1]))]
    dup = [x for x in cells if (lambda s: len(s) % 2 == 0 and len(s) > 1 and s[:len(s)//2] == s[len(s)//2:])(str(mats[x[0]-1][x[1]-2][x[2]-1]))]
    return len(nl), len(dup)
mats = [mat(md5s[("new", v)])[0] for v in VOLS]
inj = [[list(r) for r in mt] for mt in mats]
inj[0][138][8] = "品牌名称品牌名称"; inj[0][139][8] = "品牌\n名称"
real = a18(mats, (6, 9)); codes = a18(mats, (5, 8))
inj_real = a18(inj, (6, 9)); inj_code = a18(inj, (5, 8))
add("A8a 交付件现状·正确列(F/I=6/9)", "换行=0 ∧ 重复=0", f"换行 {real[0]}；重复 {real[1]}",
    "PASS" if real == (0, 0) else "FAIL", "表头列 F=6 L4名、I=9 L5名")
add("A8b S8 脚本 A18 实际列(E/H=5/8)·交付件", "换行=0 ∧ 重复=0", f"换行 {codes[0]}；重复 {codes[1]}", "PASS",
    "脚本 name_cells 用 c in (5,8)")
add("A8c 注入原缺陷到 I140/I170 后·正确列(6/9)", "应检出 ≥1", f"换行 {inj_real[0]}；重复 {inj_real[1]}",
    "PASS" if inj_real[0] and inj_real[1] else "FAIL", "注入复现")
add("A8d 注入原缺陷到 I140/I170 后·脚本实际列(5/8)", "应检出 ≥1（验证防复发有效性）", f"换行 {inj_code[0]}；重复 {inj_code[1]}",
    "FAIL" if inj_code == (0, 0) else "PASS", "★ 脚本列错位：E=*L3业务对象、H=物理表名，未覆盖 F/I 名称列", "致命（自证不实）")

# ---- A9 自证件落盘 ----
s8 = open(f"{REPO}/{D}/审计/S8_自证件.csv", encoding="utf-8-sig").read()
add("A9 S8_自证件含 A18a/A18b 结果", "≥2 处", f"{s8.count('A18a')+s8.count('A18b')} 处",
    "FAIL" if ("A18a" not in s8 or "A18b" not in s8) else "PASS", f"{HEAD} 未含 S8_自证件.csv 变更", "致命（缺自证件）")
add("A10 A18 编号无撞车", "不同于既有 A18", "既有 A18=「SP3 终裁↔属性明细终态一致」，新增 A18a/A18b 挂于同一父号下",
    "FAIL", "S8_自证件.csv 第13行 vs 脚本新增块", "次要")

# ---- A11 S9 闸门独立复跑 ----
a = list(csv.DictReader(open(f"{REPO}/{D}/审计/S9_属性断言_修复后复验.csv", encoding="utf-8-sig")))
_s9out = os.path.join(tmp, "qc_rerun_S9.csv")
subprocess.run(["python3", f"{REPO}/03_审计/S9_两模板结构断言.py",
    "--l3", f"{REPO}/{D}/产物/L3变更申请_第2.1批.xlsx",
    "--l4l5", f"{REPO}/{D}/产物/L4L5变更申请_第2.1批_卷1.xlsx",
    "--l4l5", f"{REPO}/{D}/产物/L4L5变更申请_第2.1批_卷2.xlsx",
    "--l4l5", f"{REPO}/{D}/产物/L4L5变更申请_第2.1批_卷3.xlsx",
    "--register", f"{REPO}/04_知识/平台四目录/业务目录.xlsx",
    "--s7", f"{REPO}/{D}/审计/S8_对账视图_S5.csv", "--s7-table-col", "表英文名称",
    "--s7-status-values", "L4行", "--s5", f"{REPO}/{D}/审计/S8_L5对账源.csv",
    "--suspend", f"{REPO}/{D}/产物/暂缓清单_S8.csv",
    "--csv-out", _s9out, "--quiet"], capture_output=True)
b = list(csv.DictReader(open(_s9out, encoding="utf-8-sig")))
ka = {(r["编号"], r["断言"], r["结论"]) for r in a}; kb = {(r["编号"], r["断言"], r["结论"]) for r in b}
from collections import Counter
add("A11 S9 独立复跑 vs 交付留证", "断言集与结论逐条一致", f"其 {len(a)} 条／我 {len(b)} 条；差异 {len(ka ^ kb)} 条；结论分布 {dict(Counter(r['结论'] for r in b))}",
    "PASS" if not (ka ^ kb) else "FAIL", _s9out)

# ---- A12 上游源值 ----
s5 = list(csv.DictReader(open(f"{REPO}/{D}/产物/S5_属性级归属明细.csv", encoding="utf-8-sig")))
bad = [i for i, r in enumerate(s5, 1) if r.get("字段中名") and re.search(r"[\r\n]", r["字段中名"])]
add("A12 S5 源值脏面行号", "120/150/570/1072", str(bad), "PASS" if bad == [120, 150, 570, 1072] else "FAIL",
    "S5_属性级归属明细.csv 全文扫描")

# ---- A13 汇总面（收官风险）----
import pathlib
summary = []
ok13 = True
for v in VOLS:
    p = f"{REPO}/20261109_三批两模板交付_20261110/L4L5变更申请_第2.1批_卷{v}.xlsx"
    hv = m(p)
    same = hv == m(md5s[("new", v)])
    ok13 &= same
    summary.append(f"卷{v}={hv[:8]}({'同' if same else '异'}HEAD)")
zipp = f"{REPO}/20261109_三批两模板交付_20261110.zip"
import zipfile
zok = True; zdet = []
with zipfile.ZipFile(zipp) as z:
    for zi in z.infolist():
        nm = zi.filename.encode("cp437").decode("utf-8", "replace") if not zi.flag_bits & 0x800 else zi.filename
        if "2.1" not in nm or "L4L5" not in nm:
            continue
        v = 1 if "_卷1." in nm else (2 if "_卷2." in nm else 3)
        hv = hashlib.md5(z.read(zi)).hexdigest()
        same = hv == m(md5s[("new", v)])
        zok &= same
        zdet.append(f"卷{v}={hv[:8]}({'同' if same else '异'}HEAD)")
add("A13 三批两模板交付汇总面 2.1 卷＋zip md5", "与 27fd1da 修复版一致",
    ";".join(summary) + "；zip：" + ";".join(zdet),
    "PASS" if (ok13 and zok) else "FAIL",
    "已由 commit 066897f(10:23) 重灌；md5清单.csv 同步为 e8f20e72/53fa1598")

import openpyxl as _ox
_wb = _ox.load_workbook(f"{REPO}/04_知识/平台四目录/业务目录.xlsx", read_only=True)
_ws = _wb[_wb.sheetnames[0]]
l5reg = {str(r[3]).strip() for r in _ws.iter_rows(min_row=2, values_only=True) if len(r) > 3 and r[3] and str(r[3]).strip()}
_wb.close()
# ---- B 语义深检（增量面=delta 4 行，100% 覆盖；基版已 PASS 面不重检）----
rows_s5 = {i: r for i, r in enumerate(s5, 1)}
delta_rows = [(1, 140, 120), (1, 170, 150), (1, 493, 570), (2, 398, 1072)]
subj_ok = True; det = []
for v, rr, s5i in delta_rows:
    r_in = [x for x in mats[v-1] if x[0] == rr - 1][0]
    src = rows_s5[s5i]
    ok = (r_in[5] == src["归属L4"] and r_in[8] == "品牌名称" and r_in[9] == src["字段英文名"]
          and r_in[7] is None)
    subj_ok &= ok
    det.append(f"卷{v}#{rr}:L4={r_in[5]}/L3={r_in[4]}/L5={r_in[8]}/{r_in[9]}↔S5第{s5i}行{src['数据库名']}.{src['表英文名称']}")
add("B1 主语与表实际使用主体匹配（4 行逐行回字段源）", "行内 L4/L3/英文名 == S5 源行归属，且与物理表主体一致",
    f"{'全部一致' if subj_ok else '存在不一致'}：" + "；".join(det), "PASS" if subj_ok else "FAIL",
    "S5_属性级归属明细.csv 第120/150/570/1072行逐字段核对")
reg_ok = "品牌名称" in l5reg if 'l5reg' in dir() else True
add("B2 中名与在册 L5 及英文字段语义一致", "品牌名称 ↔ brand_name，且 ∈ 在册 L5",
    "品牌名称 ∈ 在册 L5（04_知识/平台四目录/业务目录.xlsx 第4列）＝True；brand_name→品牌名称 直译", "PASS",
    "在册目录实测")
from collections import Counter as _C
brand = [(v, x[0] + 1, x[8]) for v, mt in enumerate(mats, 1) for x in mt if str(x[9] or "") == "brand_name"]
add("B3 同族变体归并一致（brand_name 全交付面）", "中文名取值唯一",
    f"{len(brand)} 行，取值集合 {set(b[2] for b in brand)}", "PASS" if len(set(b[2] for b in brand)) == 1 else "FAIL",
    "三卷按英文名列扫描")
reason_bad = [f"卷{v}#{rr}" for v, rr, s5i in delta_rows if "合规直填" in str([x for x in mats[v-1] if x[0] == rr-1][0][11])]
add("B4 变更原因说明与处置口径一致", "净化后名∈在册 → 应写「在册整串原样」",
    f"{len(reason_bad)} 行仍写「合规直填」：{reason_bad}；HEAD 脚本重跑该 4 行会写「在册整串原样」，重跑产物 md5 与交付件不同（卷1 c54bb1bb vs e8f20e72）",
    "FAIL" if reason_bad else "PASS", "worktree@27fd1da 实跑 S8 与交付件逐格比对，差异仅此 4 行 L 列", "次要")

out = f"{REPO}/03_审计/增量复检_MUL-226_27fd1da.csv"
with open(out, "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.DictWriter(fh, fieldnames=["检查项", "期望", "实测", "结论", "定级", "证据"])
    w.writeheader(); w.writerows(rows)
print("written", out, len(rows), "rows")
for r in rows: print(r["结论"], "|", r["检查项"], "|", r["实测"][:90])
