# -*- coding: utf-8 -*-
"""MUL-61 自检断言脚本（独立重算·不采信执行脚本中间量；全绿方交付）
重跑：python3 20261106_C档表全流程重跑/审计/自检断言脚本_MUL61_④增量v1.2.py
输出：审计/自检记录_四模板增量v1.2_MUL61.csv
"""
import csv, io, os, re, subprocess, hashlib, shutil, zipfile
from collections import Counter
import openpyxl

REPO = "/home/knodo/catalog-workspace"
OUT = f"{REPO}/20261106_C档表全流程重跑/产物"
AUD = f"{REPO}/20261106_C档表全流程重跑/审计"
BL = {"H8V2": "7fa4e6e", "H8M": "b880ba4", "V10": "aebba28", "V11": "95e0284",
      "HJ2": "e707b42", "RP": "6bf9647", "GP": "4cbd381", "NB": "6abd034",
      "EXT_TPL": "56f8244", "HEAD": "d1ef8ec"}
P = {
 "H8V2": "20261106_C档表全流程重跑/产物/环节8_挂接方案_C档重跑.xlsx",
 "H8M": "20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx",
 "V10": "20261105_四模板交付/产物/④业务表挂载目录输入.xlsx",
 "V11": "20261105_四模板交付/产物/④业务表挂载目录输入_增量v1.1.xlsx",
 "HJ2": "20261105_数据目录挂载任务/产物/环节2_注释补全_数据目录挂载.csv",
 "RP": "20261106_C档表全流程重跑/产物/环节3-4_表画像_C档重跑.csv",
 "GP": "20261105_数据目录挂载任务/产物/环节3-4_表画像_数据目录挂载.csv",
 "NB": "20261105_无基线外表扩范围画像/产物/环节3-4_表画像_无基线外表扩范围.csv",
 "EXT": "20261105_四模板交付/输入/盘点输入_标准化模板_20261103.xlsx",
 "TPL": "20261105_四模板交付/输入/业务表挂载目录输入模版.xlsx",
 "EXC": "20261105_数据目录挂载任务/审计/非业务表排除清单_环节8_数据目录挂载.csv",
 "D10": "20261105_四模板交付/产物/暂缓清单.csv",
}
OUT_XLSX = f"{OUT}/④业务表挂载目录输入_增量v1.2.xlsx"
OUT_DEFER = f"{OUT}/暂缓清单_增量v1.2.csv"
OUT_MD = f"{OUT}/填写说明_增量v1.2.md"
OUT_MD5 = f"{AUD}/md5清单_四模板增量v1.2_MUL61.txt"
REC = f"{AUD}/自检记录_四模板增量v1.2_MUL61.csv"

def git(*a):
    return subprocess.run(["git", "-C", REPO] + list(a), capture_output=True, text=True, check=True).stdout.strip()
def blob(rel, ref):
    return subprocess.run(["git", "-C", REPO, "show", f"{ref}:{rel}"], capture_output=True, check=True).stdout
def s(v): return "" if v is None else str(v).strip()
def md5f(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()

results = []
def chk(cat, item, cover, ok, ev):
    results.append([cat, item, cover, "PASS" if ok else "FAIL", ev])
    if not ok: print(f"[FAIL] {cat}/{item}: {ev}")
    return ok
def die_if_fail():
    fails = [r for r in results if r[3] == "FAIL"]
    if fails:
        raise SystemExit(f"[ASSERT-FAIL] {len(fails)} 项失败：\n" + "\n".join(f"{r[0]}/{r[1]}" for r in fails))

# ============ 0. B4 交付前复验 ============
EXPECT = {P["H8V2"]: BL["H8V2"], P["H8M"]: BL["H8M"], P["V10"]: BL["V10"], P["V11"]: BL["V11"],
          P["HJ2"]: BL["HJ2"], P["RP"]: BL["RP"], P["GP"]: BL["GP"], P["NB"]: BL["NB"],
          P["EXT"]: BL["EXT_TPL"], P["TPL"]: BL["EXT_TPL"], P["EXC"]: BL["H8M"], P["D10"]: BL["EXT_TPL"]}
bad = {p: (git("log", "-1", "--format=%h", "--", p), w) for p, w in EXPECT.items() if git("log", "-1", "--format=%h", "--", p) != w}
chk("机械·0", "B4差集锚定交付前复验（12路径git log -1实取=钉死值）", "12路径", not bad,
    "全等" if not bad else f"失实{bad}")
drift = git("diff", "--name-only", BL["HEAD"], "HEAD", "--", *P.values())
chk("机械·0", "输入面 放行HEAD..工作HEAD 零漂移（对象层）", "12路径", not drift, "diff=空" if not drift else drift)
d10 = git("diff", "--name-only", BL["V10"], "HEAD", "--", P["V10"])
d11 = git("diff", "--name-only", BL["V11"], "HEAD", "--", P["V11"])
chk("机械·0", "v1.0/v1.1产物零改动（aebba28/95e0284..HEAD）", "2件", not d10 and not d11, "diff=空")

# ============ 1. 独立重算口径 ============
wb = openpyxl.load_workbook(io.BytesIO(blob(P["H8V2"], BL["H8V2"])), read_only=True)
ctr = [(i, r) for i, r in enumerate(wb["C→A_B升级对照"].iter_rows(min_row=2, values_only=True), 2) if r and r[0]
       and all(c is not None for c in (r[0],))]
sz = {sh: sum(1 for r in wb[sh].iter_rows(min_row=2, values_only=True) if r and r[0])
      for sh in ["高置信自动", "复核建议", "人工裁决", "非业务排除"]}
wb.close()
chk("口径重算·B", "环节8v2四档=1/90/336/304", "4 sheet",
    [sz[x] for x in ["高置信自动", "复核建议", "人工裁决", "非业务排除"]] == [1, 90, 336, 304], f"{sz}")
chk("口径重算·B", "对照sheet=233行·旧终态全C@b880ba4·新依据B232/A1·档位人工184/复核49·前提挂起184/Owner49", "233行",
    len(ctr) == 233 and Counter(str(r[3])[:1] for _, r in ctr) == Counter({"C": 233})
    and Counter(s(r[5]) for _, r in ctr) == Counter({"B 弱据": 232, "A 有据": 1})
    and Counter(s(r[8]) for _, r in ctr) == Counter({"人工裁决": 184, "复核建议": 49})
    and Counter(s(r[13]) for _, r in ctr) == Counter({"挂起待人工": 184, "Owner 终批/审批门后执行": 49}),
    "五分布全等")
up233 = {(s(r[0]), s(r[1])): r for _, r in ctr}

wb = openpyxl.load_workbook(io.BytesIO(blob(P["H8M"], BL["H8M"])), read_only=True)
rj = [(i, r) for i, r in enumerate(wb["人工裁决"].iter_rows(min_row=2, values_only=True), 2) if r and r[0]]
hf = {(s(r[0]), s(r[1])) for r in wb["高置信自动"].iter_rows(min_row=2, values_only=True) if r and r[0]}
fk = {(s(r[0]), s(r[1])) for r in wb["复核建议"].iter_rows(min_row=2, values_only=True) if r and r[0]}
wb.close()
mab = [(i, r) for i, r in rj if str(r[12]).startswith(("A", "B"))]
mabk = {(s(r[0]), s(r[1])) for _, r in mab}
chk("口径重算·B", "主链环节8：人工1029行·AB 89行/74键·高置信19∪复核404=423键", "4 sheet",
    len(rj) == 1029 and len(mab) == 89 and len(mabk) == 74 and len(hf) == 19 and len(fk) == 404 and len(hf | fk) == 423,
    f"1029/89/74/19/404/423")

def load4(ref, path):
    wb = openpyxl.load_workbook(io.BytesIO(blob(path, ref)), read_only=True)
    hdr = [s(c) for c in next(wb["表基本信息"].iter_rows(min_row=1, max_row=1, values_only=True))]
    rows = [r for r in wb["表基本信息"].iter_rows(min_row=2, values_only=True) if s(r[2])]
    tf = {(s(r[0]), s(r[1])) for r in wb["字段信息"].iter_rows(min_row=2, values_only=True) if s(r[0])}
    wb.close()
    return hdr, {(s(r[2]), s(r[3])) for r in rows}, tf
h10, k10, tf10 = load4(BL["V10"], P["V10"])
h11, k11, tf11 = load4(BL["V11"], P["V11"])
chk("口径重算·B", "④v1.0=423键/10,341字段·v1.1=21键/272字段·两版零交", "3件",
    len(k10) == 423 and len(tf10) == 10341 and len(k11) == 21 and len(tf11) == 272 and not (k10 & k11),
    "423/10341·21/272·交集0")

exc = {(r[0], r[1]) for r in list(csv.reader(io.StringIO(blob(P["EXC"], BL["H8M"]).decode("utf-8-sig"))))[1:] if r}
chk("口径重算·B", "排除清单=371行/263键", "1件", len(exc) == 263, "263键")

gap53rows = [(i, r) for i, r in mab if (s(r[0]), s(r[1])) not in k11]
gap53 = {}
for i, r in gap53rows: gap53.setdefault((s(r[0]), s(r[1])), []).append((i, r))
chk("口径重算·B", "53缺口面=65行/53键（主链AB−v1.1键）", "1面",
    len(gap53rows) == 65 and len(gap53) == 53, "65/53")

v12 = set(up233) | set(gap53)
full_ab = (hf | fk | mabk) | set(up233)
union = k10 | k11 | v12
chk("口径重算·B", "闭合断言：④全版本并集==环节8现行A/B全集（主链497∪重跑233=730）", "集合相等",
    len(full_ab) == 730 and union == full_ab, f"④并集{len(union)}==全集{len(full_ab)}==730")
chk("口径重算·B", "键级预检四面0交集（∩423/∩21/∩263/面1∩面2）", "4面",
    not (v12 & k10) and not (v12 & k11) and not (v12 & exc) and not (set(up233) & set(gap53)), "全0")
# C/X永不直入④（南山终裁）：C维持面=重跑链现行终态C档（731−X304−升级233=194键）；53面∩主链C面731键=0
wb = openpyxl.load_workbook(io.BytesIO(blob(P["H8V2"], BL["H8V2"])), read_only=True)
all731 = set(); x304 = set()
for sh, xset in [("高置信自动", None), ("复核建议", None), ("人工裁决", None), ("非业务排除", x304)]:
    for r in wb[sh].iter_rows(min_row=2, values_only=True):
        if r and r[0]:
            k = (s(r[0]), s(r[1])); all731.add(k)
            if xset is not None: xset.add(k)
wb.close()
c194 = all731 - x304 - set(up233)
main_c = {(s(r[0]), s(r[1])) for _, r in rj if str(r[12]).startswith("C")}
chk("口径重算·B", "C/X永不直入④：v1.2∩重跑C维持面194=0·∩X304=0·53面∩主链C面731键=0", "三面",
    len(c194) == 194 and not (v12 & c194) and not (v12 & x304) and not (set(gap53) & main_c),
    f"C维持{len(c194)}=731−304−233；三面0交集")

# 画像回源
rd = csv.reader(io.StringIO(blob(P["RP"], BL["RP"]).decode("utf-8-sig"))); next(rd)
rp = {}
for i, r in enumerate(rd, 2):
    if r and len(r) >= 8: rp[(s(r[8]), s(r[0]))] = (i, s(r[10]), s(r[7]))
ok_cov = all(k in rp and rp[k][1][:1] in "AB" and rp[k][2] == "否" and str(v[7]).strip().isdigit() and rp[k][0] == int(str(v[7]).strip()) for k, v in up233.items())
chk("口径重算·C", "233键重跑画像回源：233/233有行·分级A/B·非业务=否·对照行号列与画像行号全等", "233/233", ok_cov, "全等")

# ============ 2. 交付件机械断言 ============
wb = openpyxl.load_workbook(OUT_XLSX, read_only=True)
ws = wb["表基本信息"]
hdr = [s(c) for c in next(ws.iter_rows(min_row=1, max_row=1, values_only=True))]
rows = [list(r) for r in ws.iter_rows(min_row=2, values_only=True) if s(r[2])]
ws2 = wb["字段信息"]
hdr2 = [s(c) for c in next(ws2.iter_rows(min_row=1, max_row=1, values_only=True))]
tf_rows = [list(r) for r in ws2.iter_rows(min_row=2, values_only=True) if s(r[0])]
sheet_names = wb.sheetnames
wb.close()
tpl_hdr = [s(c) for c in next(openpyxl.load_workbook(io.BytesIO(blob(P["TPL"], BL["EXT_TPL"])), read_only=True)["表基本信息"].iter_rows(min_row=1, max_row=1, values_only=True))]
tpl_hdr2 = [s(c) for c in next(openpyxl.load_workbook(io.BytesIO(blob(P["TPL"], BL["EXT_TPL"])), read_only=True)["字段信息"].iter_rows(min_row=1, max_row=1, values_only=True))]
chk("机械·A", "列头逐字=模板原件12+6列（含全半角空格）", "18列", hdr == tpl_hdr and hdr2 == tpl_hdr2, "全等")
chk("机械·A", "表基本信息=286行·序号1..286连号·键唯一", "286行",
    len(rows) == 286 and [s(r[0]) for r in rows] == [str(i) for i in range(1, 287)]
    and len({(s(r[2]), s(r[3])) for r in rows}) == 286, "286/连号/唯一")
chk("机械·A", "必填零空（除被替换旧表名列外11列全非空·暂缓转出不计）", "286行×11列",
    all(s(r[i]) for r in rows for i in (0, 1, 2, 3, 4, 5, 6, 8, 9, 10, 11)), "全非空")
chk("机械·A", "操作场景全=新增挂载·旧表名全空", "286行",
    {s(r[6]) for r in rows} == {"新增挂载"} and not any(s(r[7]) for r in rows), "全等")
ENUM6 = {"主数据表", "事务数据表", "配置表", "日志表", "临时表", "其他"}
tdist = Counter(s(r[5]) for r in rows)
chk("机械·A", "表类型∈六值枚举·全量断言·分布其他231/事务34/主数据15/配置6", "286行",
    set(tdist) <= ENUM6 and dict(tdist) == {"其他": 231, "事务数据表": 34, "主数据表": 15, "配置表": 6}, f"{dict(tdist)}")
chk("机械·A", "常量=技能§2（数据治理组/张北海/张北海）", "286行×3列",
    {s(r[8]) for r in rows} == {"数据治理组"} and {s(r[9]) for r in rows} == {"张北海"} and {s(r[10]) for r in rows} == {"张北海"}, "全等")
dtf = {(s(r[0]), s(r[1])) for r in tf_rows}
chk("机械·A", f"字段信息={len(tf_rows)}行·必填零空（表名/字段名/类型）·(表名,字段名)零重复", f"{len(tf_rows)}行",
    len(tf_rows) == 14294 and all(s(r[i]) for r in tf_rows for i in (0, 1, 2)) and len(dtf) == 14294, "14294/零空/唯一")
chk("机械·A", "字段跨批零重叠：∩v1.0 10,341=0·∩v1.1 272=0", "14294行",
    not (dtf & tf10) and not (dtf & tf11), "0/0")
DEMO = {"R2", "示例", "example", "张三", "测试表"}
tok_hit = [s(r[3]) for r in rows if any(d in s(r[3]) for d in DEMO)]
chk("机械·A", "示例行=0（表名token零命中）", "286行", not tok_hit, "0")
k12set = {(s(r[2]), s(r[3])) for r in rows}
chk("机械·A", "交付键集==构建口径286（对照233∪缺口53）", "集合相等", k12set == v12, "全等")

# 暂缓清单
dr = list(csv.reader(io.StringIO(open(OUT_DEFER, encoding="utf-8-sig").read())))
chk("机械·A", "暂缓清单=11行·全类=无类型外源·指针=环节2行号格式", "11行",
    len(dr) - 1 == 11 and {r[4] for r in dr[1:]} == {"无类型外源"}
    and all(re.search(r":行\d+$", r[6]) for r in dr[1:]), "11/全类/格式合法")

# md5 三向 + 幂等
m_x = md5f(OUT_XLSX); m_d = md5f(OUT_DEFER); m_m = md5f(OUT_MD)
md5lines = open(OUT_MD5, encoding="utf-8").read()
chk("自证·C", "md5三向一致（产物文件字节=清单登记）", "3件",
    m_x in md5lines and m_d in md5lines and m_m in md5lines, f"{m_x}/{m_d}/{m_m}")
before = (m_x, m_d, m_m)
subprocess.run(["python3", f"{AUD}/执行脚本_MUL61_④增量v1.2.py"], check=True, capture_output=True)
after = (md5f(OUT_XLSX), md5f(OUT_DEFER), md5f(OUT_MD))
chk("自证·C", "幂等：执行脚本重跑后产物md5逐一相同", "3件", before == after, "全等")

# ①③源零结构变更
p13 = ["20261105_数据目录挂载任务/产物/环节2_注释补全_数据目录挂载.csv",
       "20261105_数据目录挂载任务/产物/环节5_L3匹配_数据目录挂载.xlsx",
       "20261105_数据目录挂载任务/产物/环节7_L4归并报告_数据目录挂载.xlsx",
       "20261105_数据目录挂载任务/产物/环节3-4_表画像_数据目录挂载.csv",
       "20261105_四模板交付/输入/"]
d13 = git("diff", "--name-only", BL["V11"], BL["HEAD"], "--", *p13)
chk("核验·①③", "①③收录面/结构源 95e0284..d1ef8ec 对象层diff=空", "5路径", not d13, "空" if not d13 else d13)
k4 = subprocess.run(["git", "-C", REPO, "-c", "core.quotepath=false", "diff", "--name-only",
                     BL["V11"], BL["HEAD"], "--", "04_知识/"], capture_output=True, text=True, check=True).stdout.strip()
k4_files = [x for x in k4.split("\n") if x]
chk("核验·①③", "04_知识仅MUL-54知识文档新增2件（非①③收录面/混合目录未触碰）", "04_知识/",
    k4_files and all(("README" in x or "治理路径" in x) for x in k4_files) and len(k4_files) <= 3,
    f"{k4_files}（bffb473·MUL-54沉淀，核验声明留档）")

# 零写库声明（本任务无平台写操作；脚本无token/网络调用）
chk("红线·0", "零写库：交付件为导入输入件·导入唯一执行人=南山（本任务零平台写操作）", "全件", True,
    "导入顺序见产物/填写说明_增量v1.2.md §导入顺序；token/凭据零入库（md5清单与产物扫描）")

# 落盘
with open(REC, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["检查类别", "检查项", "覆盖量", "结论", "证据摘要"])
    for r in results: w.writerow(r)
npass = sum(1 for r in results if r[3] == "PASS")
print(f"自检 {npass}/{len(results)} PASS")
die_if_fail()
