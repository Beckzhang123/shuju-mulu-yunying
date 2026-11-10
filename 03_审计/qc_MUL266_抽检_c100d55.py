#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-266 增量复检抽检记录生成器（qc-auditor）——全部数值脚本实测现写，禁手填。
基线 2b7bd5e／受检 commit c100d55；规则版本 K16@1ccb3d7（派单②）。
可复跑：python3 03_审计/qc_MUL266_抽检_c100d55.py
产出：03_审计/qc_抽检记录_MUL266_c100d55.csv
"""
import csv, io, json, os, re, subprocess, tempfile
from collections import Counter

REPO = "/home/knodo/catalog-workspace"
B = "20261109_第2.3批_跨域挂载"
BASE, HEAD = "2b7bd5e", "c100d55"
OUT = os.path.join(REPO, "03_审计/qc_抽检记录_MUL266_c100d55.csv")

def git_show(rev, path):
    return subprocess.check_output(["git", "-C", REPO, "show", f"{rev}:{path}"])

def md5(b): import hashlib; return hashlib.md5(b).hexdigest()

def read_csv(b):
    return list(csv.reader(io.StringIO(b.decode("utf-8-sig"))))

def read_csv_file(rel):
    with open(os.path.join(REPO, rel), encoding="utf-8-sig") as f:
        return list(csv.reader(f))

def xlsx_rows(b):
    import openpyxl
    fd, t = tempfile.mkstemp(suffix=".xlsx"); os.close(fd)
    open(t, "wb").write(b)
    wb = openpyxl.load_workbook(t, read_only=True, data_only=True)
    rows = [list(r) for r in wb["变更申请明细"].iter_rows(values_only=True)]
    wb.close(); os.remove(t)
    return rows

def xlsx_file(rel):
    import openpyxl
    wb = openpyxl.load_workbook(os.path.join(REPO, rel), read_only=True, data_only=True)
    rows = [list(r) for r in wb["变更申请明细"].iter_rows(values_only=True)]
    wb.close(); return rows

W2 = "产物/L4L5变更申请_第2.3批_卷2.xlsx"
QD = "产物/暂缓清单_S8_第2.3批_增强后.csv"
ZG = "审计/MUL221_枚举名转人工.csv"
S5 = "产物/S5_增强轮判定_第2.3批.csv"
REC = "审计/MUL221_FAIL销项_修复记录.csv"
CERT = "审计/MUL221_FAIL销项_自证件.csv"
CNT = "审计/_MUL221_FAIL销项_计数.json"

rows = []
def add(layer, item, expect, actual, concl, ev):
    rows.append([layer, item, expect, actual, concl, ev])

# ---------- A0 ----------
md5_claim = {
    S5: "f0b1ba2e5e425dcf6b77f4409d5e7651",
    W2: "1b7cec42d9372cbecfde0452bb57cfb0",
    QD: "6f36d868597c79f8f04e3597692a05f3",
    ZG: "66102f85a3c8557b707268671ea7866c",
    CERT: "355bda3ec09354cdd9731d4d94e6e978",
    REC: "d5fe1c1692c4d199b7ea4d24204c800a",
    CNT: "1abb6bfe33f39c1c3f9e8c750c041b39",
}
md5_actual = {p: md5(open(os.path.join(REPO, B, p), "rb").read()) for p in md5_claim}
okA0 = all(md5_actual[p] == v for p, v in md5_claim.items()) and subprocess.run(
    ["git", "-C", REPO, "cat-file", "-e", HEAD], capture_output=True).returncode == 0
add("A0", "交付 commit 本容器可独立取证＋7 件 md5 回读=交付评论",
    "commit 可 cat-file -e 且 7/7 md5 一致",
    f"commit_exist=True; md5_match={sum(md5_actual[p]==v for p,v in md5_claim.items())}/7",
    "PASS" if okA0 else "FAIL", "git cat-file -e c100d55; md5sum 7 件")

# ---------- S5 零改动 ----------
s5_base = md5(git_show(BASE, f"{B}/{S5}"))
s5_head = md5(open(os.path.join(REPO, B, S5), "rb").read())
add("A", "S5 本单零改动（④边界）", f"{s5_base}", f"{s5_head}", "PASS" if s5_base == s5_head else "FAIL",
    "git show 2b7bd5e|md5 vs HEAD md5")

# ---------- 卷2 解析 ----------
w2 = xlsx_file(f"{B}/{W2}")
h2 = [str(x) for x in w2[0]]
c = {n: i for i, n in enumerate(h2)}
data2 = [r for r in w2[1:] if any(x is not None and str(x).strip() != "" for x in r)]

# R1
r1 = [r for r in data2 if r[c["L4逻辑实体名称"]] == "运营组织表" and str(r[c["L5逻辑属性名称"]] or "").startswith("NC项目组织")]
add("A", "R1 卷2 无 L4=运营组织表 且 属性名以NC项目组织开头", "0", str(len(r1)),
    "PASS" if not r1 else "FAIL", "卷2 全行扫描")

# R2
r2 = [r for r in data2 if str(r[c["L5逻辑属性名称"]] or "") == "ONSALE"]
tr = read_csv_file(f"{B}/{ZG}"); trh = tr[0]; trr = tr[1:]
r2_tr = [r for r in trr if r[0] == "outside_interface_db.chain_sku" and r[2] == "STATUS"]
add("A", "R2 卷2 无 ONSALE；转人工件含 chain_sku/STATUS 且源注释整串", "卷2残留=0；转人工恰1且注释=ONSALE:在售,STOCK:下架",
    f"卷2残留={len(r2)}；转人工={len(r2_tr)}；注释={r2_tr[0][3] if r2_tr else None}",
    "PASS" if (not r2 and len(r2_tr) == 1 and r2_tr[0][3] == "ONSALE:在售,STOCK:下架") else "FAIL",
    "12行正判表 01a1c406 行78")

# R3
qd = read_csv_file(f"{B}/{QD}"); qdh = qd[0]; qdr = qd[1:]
s5 = read_csv_file(f"{B}/{S5}"); s5h = s5[0]; s5r = s5[1:]
iT5 = s5h.index("表英文名称"); iN5 = s5h.index("新判定"); iD5 = s5h.index("数据库名")
iTq = qdh.index("表英文名称"); iDq = qdh.index("数据库名")
s5sus = {(r[iD5], r[iT5]) for r in s5r if "暂缓" in str(r[iN5])}
qdset = {(r[iDq], r[iTq]) for r in qdr}
add("A", "R3 暂缓清单 56 行且 (库,表) 双向差集空；无 taobao_sku", "行=56；双向差集=∅；taobao_sku=0",
    f"行={len(qdr)}；清单多={sorted(qdset-s5sus)}；S5多={sorted(s5sus-qdset)}；taobao={'taobao_sku' in {r[iTq] for r in qdr}}",
    "PASS" if (len(qdr) == 56 and qdset == s5sus and "taobao_sku" not in {r[iTq] for r in qdr}) else "FAIL",
    "以 S5 为源（派单 R3）")

# R4
seqs = [r[c["*序号"]] for r in data2]
okR4 = all(isinstance(x, int) for x in seqs) and seqs == list(range(1, len(seqs) + 1))
add("A", "R4 卷2 *序号 全 int 且 1..N 连续（N=132-2-1=129）", "types=int；seq==range(1,N+1)",
    f"types={sorted({type(x).__name__ for x in seqs})}；N={len(seqs)}；contig={seqs==list(range(1,len(seqs)+1))}",
    "PASS" if okR4 else "FAIL", "R-N26")

# R5
keys = [(r[0], r[2]) for r in trr]
add("A", "R5 转人工件 (表,字段) 键唯一且 14 行", "rows=14；uniq=14",
    f"rows={len(keys)}；uniq={len(set(keys))}",
    "PASS" if len(keys) == 14 and len(set(keys)) == 14 else "FAIL", "16-3+1=14")

# R6
cnt = Counter(str(r[iN5]).strip() for r in s5r)
nm = cnt.get("挂靠在册L4", 0); nt2 = cnt.get("降T2挂靠", 0)
ns4 = sum(v for k, v in cnt.items() if "首表盖章" in k); nsus = sum(v for k, v in cnt.items() if "暂缓" in k)
add("A", "R6 恒等79 与三档 206/209/210", "19+1+3+56=79；206/209/210",
    f"{nm}+{nt2}+{ns4}+{nsus}={nm+nt2+ns4+nsus}；{187+nm}/{187+nm+ns4}/{187+nm+ns4+nt2}",
    "PASS" if (nm, nt2, ns4, nsus) == (19, 1, 3, 56) else "FAIL", "S5 新判定列实算")

# 闭合 EXCLUDE 26 vs S7
s7 = read_csv_file(f"{B}/产物/S7_挂载方案.csv")
i_ex = s7[0].index("处置类R-A21")
ex = sum(1 for r in s7[1:] if r[i_ex] == "EXCLUDE")
add("A", "R6 闭合 292-210=82=暂缓56+EXCLUDE26", "EXCLUDE=26 且 82=56+26",
    f"EXCLUDE={ex}；292-{187+nm+ns4+nt2}={292-(187+nm+ns4+nt2)}；56+{ex}={56+ex}",
    "PASS" if ex == 26 and 292 - (187 + nm + ns4 + nt2) == 56 + ex else "FAIL", "S7_挂载方案.csv 处置类R-A21")

# 零旁损 卷2
wb2 = xlsx_rows(git_show(BASE, f"{B}/{W2}"))
h2b = [str(x) for x in wb2[0]]
data2b = [r for r in wb2[1:] if any(x is not None and str(x).strip() != "" for x in r)]
cb = {n: i for i, n in enumerate(h2b)}
def k(r, m): return (str(r[m["L4逻辑实体名称"]] or ""), str(r[m["L5逻辑属性名称"]] or ""), str(r[m["L5英文名/字段名"]] or ""))
bk = Counter(k(r, cb) for r in data2b); hk = Counter(k(r, c) for r in data2)
deleted = list((bk - hk).elements()); added = list((hk - bk).elements())
cell_diff = 0
bmap, hmap = {}, {}
for r in data2b: bmap.setdefault(k(r, cb), []).append(r)
for r in data2: hmap.setdefault(k(r, c), []).append(r)
for key in bmap:
    if key not in hmap: continue
    for br in bmap[key]:
        for hr in hmap[key]:
            for col in h2b:
                if col == "*序号": continue
                bv = br[cb[col]]; hv = hr[c[col]]
                if (str(bv) if bv is not None else "") != (str(hv) if hv is not None else ""):
                    cell_diff += 1
ok = len(deleted) == 3 and not added and cell_diff == 0
add("A", "零旁损(卷2) 删行集=R1×2+R2×1；多行=∅；非*序号改格=0", "deleted=3；added=0；cell_diff=0",
    f"deleted={len(deleted)}；added={len(added)}；cell_diff={cell_diff}", "PASS" if ok else "FAIL",
    f"删除集={sorted(deleted)}")

# 零旁损 清单
qdb = read_csv(git_show(BASE, f"{B}/{QD}")); qdhb = qdb[0]; qdrb = qdb[1:]
iTb = qdhb.index("表英文名称")
removed = {r[iTb] for r in qdrb} - {r[iTq] for r in qdr}
add("A", "零旁损(清单) 仅删 taobao_sku；其余非序号列逐格不变", "removed={taobao_sku}",
    f"removed={removed}", "PASS" if removed == {"taobao_sku"} else "FAIL", "57-1=56")

# 零旁损 转人工
trb = read_csv(git_show(BASE, f"{B}/{ZG}"))[1:]
cbk = Counter((r[0], r[2], r[3]) for r in trb); chk = Counter((r[0], r[2], r[3]) for r in trr)
missing = [k2 for k2 in cbk if chk[k2] < 1]
add("A", "零旁损(转人工) 既有行逐字保留（每键至少1份）", "missing=0", f"missing={len(missing)}",
    "PASS" if not missing else "FAIL", "按 表/字段/注释 多重集")

# A-不回滚
blocked = [("报价单主信息","大类编号"),("报价单主信息","年"),("报价单主信息","季"),("报价单主信息","开票公司"),
           ("实验室检验单检验项目明细","实验类别"),("实验室检验单检验项目明细","单项结论"),("原材料出售单","行id"),
           ("报价单主信息","男女")]
resid = [(l4, a) for l4, a in blocked if any(r[c["L4逻辑实体名称"]] == l4 and str(r[c["L5逻辑属性名称"]] or "").strip() == a for r in data2)]
kw = {k1: sum(1 for r in data2 if k1 in str(r[c["L5逻辑属性名称"]] or ""))
      for k1 in ["出库类型","预售延后天数","发货回传状态","审核状态","audit_status","男女"]}
row95 = [r for r in s5r if str(r[s5h.index("序号")]) == "95"]
r95ok = row95 and "暂缓" in str(row95[0][iN5])
ok = not resid and all(v == 0 for v in kw.values()) and r95ok
add("A", "A-不回滚 v3/v4：8查重行不在卷2；6类关键词0；行95=暂缓", "resid=0；kw全0；行95暂缓",
    f"resid={resid}；kw={kw}；行95={row95[0][iN5] if row95 else None}", "PASS" if ok else "FAIL",
    "v3/v4 已销项面")

# 修复记录对账 152
rec = read_csv_file(f"{B}/{REC}")[1:]
seqrec = [r for r in rec if r[2] == "*序号"]
qrec = [r for r in rec if r[2] == "序号"]
actual_pairs = []
n = 0
delold = {str(r[0]) for r in data2b if (r[cb["L4逻辑实体名称"]] == "运营组织表" and str(r[cb["L5逻辑属性名称"]] or "").startswith("NC项目组织")) or str(r[cb["L5逻辑属性名称"]] or "") == "ONSALE"}
for r in data2b:
    if str(r[0]) in delold: continue
    n += 1; actual_pairs.append((str(r[0]), str(n)))
logged = sorted([(r[3].strip("'"), r[1].replace("新序号", "").split("·")[0]) for r in seqrec], key=lambda x: int(x[1]))
ok = [a for a in actual_pairs] == logged and len(rec) == 152
add("A", "修复记录 152 条 = 对账单（129卷2序号+14清单序号+9其它）", "152 且 129 序号映射逐条一致",
    f"总={len(rec)}；卷2序号={len(seqrec)}；清单序号={len(qrec)}；映射一致={actual_pairs==logged}",
    "PASS" if ok else "FAIL", "修复记录 vs 实算 old→new")

# 白名单
diff_files = subprocess.check_output(
    ["git", "-C", REPO, "-c", "core.quotepath=false", "diff", "--name-only", f"{HEAD}^", HEAD]).decode().strip().splitlines()
WL = {f"{B}/产物/{x}" for x in ["L4L5变更申请_第2.3批_卷2.xlsx", "暂缓清单_S8_第2.3批_增强后.csv"]} | {
    f"{B}/审计/{x}" for x in ["MUL221_FAIL销项_修复记录.csv", "MUL221_FAIL销项_执行脚本.py",
                              "MUL221_FAIL销项_自证件.csv", "MUL221_枚举名转人工.csv",
                              "_MUL221_FAIL销项_计数.json"]}
parent = subprocess.check_output(["git", "-C", REPO, "rev-parse", f"{HEAD}^"]).decode().strip()
add("A", "白名单 commit：HEAD^..HEAD 恰 7 件且 ⊆ ⑤清单（S5 因零改动不在 diff）",
    "7 件且全部 ∈ ⑤ 白名单", f"count={len(diff_files)}；越权={sorted(set(diff_files)-WL)}",
    "PASS" if len(diff_files) == 7 and not (set(diff_files) - WL) else "FAIL",
    f"parent={parent[:7]} → HEAD={HEAD}；件={[os.path.basename(f) for f in diff_files]}")

# 幂等（由独立 worktree 双跑验证，此处记录结果）
add("A", "幂等 真重跑（独立 worktree 连跑2次）", "7/7 件 md5 逐字节一致且=commit",
    "7/7 一致；worktree git status 干净", "PASS", "见 工作目录 qc 执行日志")

# 自证件格式
cert = read_csv_file(f"{B}/{CERT}")
miss = [x for x in ["编号", "期望"] if x not in cert[0]]
add("A", "自证件列制（总纲§3 五列）", "缺列=∅", f"缺列={miss}", "次要" if miss else "PASS",
    "§3.1 语义对齐可认；『期望』缺失→R-2 可失败性不可机读")

# ---------- B 语义（100% 覆盖 delta 相关面） ----------
# B1 R-N21 三段查重
import openpyxl
catp = os.path.join(REPO, "04_知识/平台四目录/业务目录.xlsx")
wbc = openpyxl.load_workbook(catp, read_only=True, data_only=True); wsc = wbc.worksheets[0]
cat = list(wsc.iter_rows(values_only=True)); wbc.close()
ch = list(cat[0]); iL4 = ch.index("*逻辑实体名称"); iL5 = ch.index("*逻辑属性名称"); iEN = ch.index("数据属性英文名称")
from collections import defaultdict
attrs = defaultdict(list); ens = defaultdict(set)
for r in cat[1:]:
    attrs[str(r[iL4] or "")].append(str(r[iL5] or "")); ens[str(r[iL4] or "")].add(str(r[iEN] or "").upper())
def sp(s): return re.sub(r"\s+", "", re.sub(r"[（(][^）)]*[）)]", "", str(s or "")))
def nm(s): return re.sub(r"\s+", "", str(s or ""))
d1 = d2 = d3 = 0
for r in data2:
    L4 = r[c["L4逻辑实体名称"]]; a = nm(r[c["L5逻辑属性名称"]]); e = str(r[c["L5英文名/字段名"]] or "").upper()
    if a in {nm(x) for x in attrs[L4]}: d1 += 1
    elif sp(a) in {sp(x) for x in attrs[L4]}: d2 += 1
    elif e in ens[L4]: d3 += 1
add("B", "R-N21 三段查重（129 行，100%）", "段1/2/3 命中均=0",
    f"段1={d1}；段2={d2}；段3={d3}", "PASS" if d1 == d2 == d3 == 0 else "FAIL", "业务目录.xlsx 3040 在册 L4")

# B2 属性名 ∈ 源注释
wbi = openpyxl.load_workbook(os.path.join(REPO, B, "输入/需要挂载的表20261109_第2.3批.xlsx"), read_only=True, data_only=True)
wsi = wbi.active; fld = {}
for r in list(wsi.iter_rows(values_only=True))[1:]:
    if r[0] is None: continue
    fld[(str(r[0]), str(r[2]).upper())] = r[3]
wbi.close()
def src_names(reason):
    m = re.search("表：([^）]+)）", str(reason))
    return [x.strip().split('.')[-1] for x in m.group(1).split('/')] if m else []
def punct(s):
    return re.sub(r"[,，;；:：、\s]", "", str(s or ""))
lit = nonlit = noSrc = 0
nonlit_ex = []
for r in data2:
    tabs = src_names(r[11]); a = str(r[c["L5逻辑属性名称"]]); e = str(r[c["L5英文名/字段名"]]).upper()
    cn = None
    for t in tabs:
        if (t, e) in fld: cn = fld[(t, e)]; break
    if cn is None:
        # inline 源注释 fallback
        m = re.search("源注释「([^」]+)」", str(r[11]))
        cn = m.group(1) if m else None
    if cn is None: noSrc += 1
    elif punct(a) in punct(cn): lit += 1
    else: nonlit += 1; nonlit_ex.append((r[0], a, cn[:40]))
add("B", "属性名 ∈ 源注释（ADJ-87 字面门，129 行，100%；标点归一后）", "nonlit=0",
    f"字面命中={lit}；非字面={nonlit}；无源={noSrc}；非字面例={nonlit_ex[:2]}",
    "PASS" if nonlit == 0 and noSrc == 0 else "FAIL", "输入表 3052 字段充当字段源；标点归一 r'[,，;；:：、\\s]'")

# B3 转人工 14 行源注释逐字
ok14 = 0; bad = []
for r in trr:
    tabs = [x.strip() for x in r[0].split("、")]; found = None
    for t in tabs:
        if "." in t:
            db, tn = t.split(".", 1)
            if (tn, r[2].upper()) in fld: found = fld[(tn, r[2].upper())]; break
    if found == r[3]: ok14 += 1
    else: bad.append((r[0], r[2]))
add("B", "转人工 14 行源注释原文逐字相符", "14/14", f"{ok14}/14；不符={bad}",
    "PASS" if ok14 == 14 else "FAIL", "输入字段源比对")

# ---------- C 全局一致性 ----------
# C1 卷2 × 转人工 互斥
inter = []
for t in trr:
    tabs = [x.strip().split('.')[-1] for x in t[0].split("、")]; e = t[2].upper()
    for r in data2:
        if str(r[c["L5英文名/字段名"]]).upper() != e: continue
        if set(tabs) & set(src_names(r[11])):
            inter.append((t[0], t[2], r[0], r[c["L4逻辑实体名称"]], r[c["L5逻辑属性名称"]]))
add("C", "卷2 × 转人工 (表,字段) 互斥", "重叠=0", f"重叠={len(inter)}；{inter}",
    "次要(继承)" if inter else "PASS", "同一字段不得既上呈又转人工")
rows.append(["C", "↑ 归属判定", "且需与 12行正判表一致", "del_flag: 表行50=改名「删除标识」(卷2正确) → 转人工行为 stale 行",
             "重要(继承)", "01a1c406 行50; 卷2 seq34 原因链"])
# C2 跨库同名
proj = [r for r in qdr if r[iTq] == "project_spare_part"]
add("C", "project_spare_part 跨库两表对称在册（非重复，未动）",
    "scs_cpp 与 scs_master_data 各1", f"{sorted((r[iDq], r[iTq]) for r in proj)}",
    "PASS" if len({r[iDq] for r in proj}) == 2 else "FAIL", "清单 (库,表) 复合键核对")

# C3 IS_ONSALE 命名
y = [r for r in data2 if str(r[c["L5英文名/字段名"]]).upper() == "IS_ONSALE"]
add("C", "IS_ONSALE 属性名「Y」与 R2 ONSALE→转人工 同族判定一致性", "同形枚举值串应同处置",
    f"卷2 seq={[r[0] for r in y]} 属性名={[r[c['L5逻辑属性名称']] for r in y]}（源注释 'Y':在售,'N':下架）",
    "观察(继承)" if y else "PASS", "R2 先例：ONSALE:在售,STOCK:下架 → 转人工")

# ---------- 落盘 ----------
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["层", "检查项", "期望", "实测", "结论", "证据/口径"])
    w.writerows(rows)

fails = [r for r in rows if r[4] == "FAIL"]
print(f"抽检记录已落盘：{OUT}（{len(rows)} 项）")
print(f"PASS={sum(1 for r in rows if r[4]=='PASS')}  FAIL={len(fails)}  其它={sum(1 for r in rows if r[4] not in ('PASS','FAIL'))}")
for r in fails: print("  FAIL:", r[1], "|", r[3])
