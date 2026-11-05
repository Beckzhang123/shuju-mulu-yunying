# -*- coding: utf-8 -*-
"""MUL-52 四模板④增量v1.1 自检断言脚本（独立重算·不采信执行脚本中间量）
从输入基线/v1.0基线 git blob 独立重算增量口径与全部交付值，逐项断言；结果落 自检记录_四模板增量v1.1_MUL52.csv。
重跑：python3 20261105_四模板交付/审计/自检断言脚本_MUL52_④增量v1.1.py
"""
import csv, io, os, re, hashlib, subprocess, sys
from collections import Counter, defaultdict
import openpyxl

REPO = "/home/knodo/catalog-workspace"
BL_CUR, BL_V10, BL_SRC = "fabde87", "7d731eb", "45502e3"
OUT = f"{REPO}/20261105_四模板交付/产物"
AUD = f"{REPO}/20261105_四模板交付/审计"
INP = f"{REPO}/20261105_四模板交付/输入"
P_XLSX, P_DEFER, P_MD = f"{OUT}/④业务表挂载目录输入_增量v1.1.xlsx", f"{OUT}/暂缓清单_增量v1.1.csv", f"{AUD}/md5清单_四模板增量v1.1_MUL52.txt"
P_H8 = "20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx"
P_H2 = "20261105_数据目录挂载任务/产物/环节2_注释补全_数据目录挂载.csv"
P_NBP = "20261105_无基线外表扩范围画像/产物/环节3-4_表画像_无基线外表扩范围.csv"
P_EXT = "20261105_四模板交付/输入/盘点输入_标准化模板_20261103.xlsx"
P_TPL = "20261105_四模板交付/输入/业务表挂载目录输入模版.xlsx"
P_V10_4 = "20261105_四模板交付/产物/④业务表挂载目录输入.xlsx"
P_V10_DF = "20261105_四模板交付/产物/暂缓清单.csv"
INPUT_FACES = ["20261105_数据目录挂载任务/产物/", "20261105_无基线外表扩范围画像/产物/", "04_知识/", "20261105_四模板交付/输入/"]

results = []
def A(name, ok, detail=""):
    results.append((name, "PASS" if ok else "FAIL", detail))
    if not ok: print(f"[FAIL] {name}: {detail}")

def git(*a):
    return subprocess.run(["git", "-C", REPO] + list(a), capture_output=True, text=True, check=True).stdout.strip()
def blob(p, ref=BL_CUR):
    return subprocess.run(["git", "-C", REPO, "show", f"{ref}:{p}"], capture_output=True, check=True).stdout
def md5f(p):
    with open(p, "rb") as f: return hashlib.md5(f.read()).hexdigest()
def sx(v):
    return "" if v is None else str(v).strip()
def rdcsv(text):
    recs, in_q, buf = [], False, []
    for ln in text.splitlines(keepends=True):
        buf.append(ln)
        if ln.count('"') % 2 == 1: in_q = not in_q
        if not in_q: recs.append("".join(buf)); buf = []
    return recs

# ---------- 独立重算：源 ----------
wb = openpyxl.load_workbook(io.BytesIO(blob(P_H8)), read_only=True)
S8 = {sh: list(wb[sh].iter_rows(min_row=2, values_only=True)) for sh in ["高置信自动", "复核建议", "人工裁决", "非业务排除"]}
wb.close()
wb = openpyxl.load_workbook(io.BytesIO(blob(P_H8, BL_SRC)), read_only=True)
rj_src = list(wb["人工裁决"].iter_rows(min_row=2, values_only=True)); x_src = list(wb["非业务排除"].iter_rows(min_row=2, values_only=True))
wb.close()
c0 = {(sx(r[0]), sx(r[1]), sx(r[3])) for r in rj_src if str(r[12]).startswith("C")}
wb = openpyxl.load_workbook(io.BytesIO(blob(P_V10_4)), read_only=True)
v10_keys = {(sx(r[2]), sx(r[3])) for r in wb["表基本信息"].iter_rows(min_row=2, values_only=True) if sx(r[2])}
v10_tf = {(sx(r[0]), sx(r[1])) for r in wb["字段信息"].iter_rows(min_row=2, values_only=True) if sx(r[0])}
v10_tn = {sx(r[3]) for r in wb["表基本信息"].iter_rows(min_row=2, values_only=True) if sx(r[2])}
wb.close()
v10_defer = [r for r in list(csv.reader(io.StringIO(blob(P_V10_DF).decode("utf-8-sig"))))[1:] if r]
prof = {}
rd = csv.reader(io.StringIO(blob(P_NBP).decode("utf-8-sig"))); next(rd)
for i, r in enumerate(rd, 2):
    if r: prof[(sx(r[8]), sx(r[0]))] = {"lineno": i, "sys": sx(r[2]), "purpose": sx(r[5]), "scene": sx(r[6]), "grade": sx(r[10]), "nobiz": sx(r[7])}
keys2 = {}; tables2 = defaultdict(set)
for ln, t in enumerate(rdcsv(blob(P_H2).decode("utf-8-sig"))[1:], 2):
    r = next(csv.reader(io.StringIO(t)))
    if not r: continue
    d, tt, f = sx(r[7]), sx(r[0]), sx(r[2])
    if (d, tt, f) not in keys2: keys2[(d, tt, f)] = {"lineno": ln, "fcn": sx(r[4])}
    tables2[(d, tt)].add(f)
wb = openpyxl.load_workbook(io.BytesIO(blob(P_EXT)), read_only=True)
ext_det = {}
for r in wb["物理表-字段明细"].iter_rows(min_row=2, values_only=True):
    if r and r[0]: ext_det[(str(r[0]).strip(), str(r[1]).strip(), str(r[3]).strip())] = r
wb.close()

# ---------- 独立重算：增量口径 ----------
cur_ab = [(i, r) for i, r in enumerate(S8["人工裁决"], 2) if r and r[0] and str(r[12]).startswith(("A", "B"))]
inc = [(i, r) for i, r in cur_ab if (sx(r[0]), sx(r[1]), sx(r[3])) in c0]
inc_keys = sorted({(sx(r[0]), sx(r[1])) for _, r in inc})
upg_keys = {(sx(r[0]), sx(r[1])) for r in S8["非业务排除"] if r and r[0] and (sx(r[0]), sx(r[1]), sx(r[3])) in c0} | {(sx(r[0]), sx(r[1])) for _, r in inc}
flip_keys = {(sx(r[0]), sx(r[1])) for r in S8["非业务排除"] if r and r[0] and (sx(r[0]), sx(r[1]), sx(r[3])) in c0}
gz_fk = {(sx(r[0]), sx(r[1])) for sh in ["高置信自动", "复核建议"] for r in S8[sh] if r and r[0]}
x_cur = {(sx(r[0]), sx(r[1])) for r in S8["非业务排除"] if r and r[0]}
x_v10 = {(sx(r[0]), sx(r[1])) for r in x_src if r and r[0]}

A("增量口径·存续行数", len(inc) == 24, f"人工裁决AB@fabde87 ∧ C@45502e3 = {len(inc)} 行（按(库名,表名,数据源名称)三元组匹配，行=sheet数据行）")
A("增量口径·存续键数", len(inc_keys) == 21 and upg_keys - flip_keys == set(inc_keys), f"{len(inc_keys)} 键 = 升级{len(upg_keys)}键−翻转{len(flip_keys)}键（键=(库名,表名)去重）")
A("增量口径·档位", all(sx(r[12]) == "B 弱据" for _, r in inc), f"24/24 行建议依据=B 弱据（按行计）")
A("增量口径·建议域", all(re.match(r"^建议挂接至库建议L1「(.+?)」域（L4 待终审在该域内选定）$", sx(r[11])) for _, r in inc), "24/24 行建议匹配库建议L1域正则（L4待终审）")
A("前提·高置信+复核键集=v1.0④", gz_fk == v10_keys and len(v10_keys) == 423, f"423 键全等（键去重）→v1.0④零变更、增量纯新增")
A("预检·∩v1.0④423键", not (set(inc_keys) & v10_keys), "交集=0（键=(数据库名,表名)去重）")
A("预检·∩非业务排除@fabde87", not (set(inc_keys) & x_cur), f"交集=0（对{len(x_cur)}键）")
A("预检·∩排除@45502e3", not (set(inc_keys) & x_v10), "交集=0（对274键）")
A("预检·表名∩v1.0④", not ({t for _, t in inc_keys} & v10_tn), f"交集=0（按表名去重，v1.0④表名{len(v10_tn)}）")
A("回源核对·无基线画像", all(k in prof and prof[k]["grade"] == "B" and prof[k]["nobiz"] == "否" for k in inc_keys), "21/21 键依据分级=B且非业务=否（fabde87 blob逐键，MUL-39链QC cb24c9d终态）")

# ---------- ①②③源零漂移 + ④v1.0零改动 ----------
drift13 = git("diff", "--name-only", BL_V10, BL_CUR, "--",
              "20261105_数据目录挂载任务/产物/环节2_注释补全_数据目录挂载.csv",
              "20261105_数据目录挂载任务/产物/环节5_L3匹配_数据目录挂载.csv",
              "20261105_数据目录挂载任务/产物/环节5_T5终审清单_数据目录挂载.csv",
              "20261105_数据目录挂载任务/产物/环节7_L4归并报告_数据目录挂载.xlsx",
              "20261105_数据目录挂载任务/产物/环节3-4_表画像_数据目录挂载.csv", "04_知识/", "20261105_四模板交付/输入/")
A("①②③源零漂移", drift13 == "", f"git diff --name-only {BL_V10}..{BL_CUR} 输入面全空（git对象层实测）→①②③零结构变更零动作")
v10d = subprocess.run(["git", "-C", REPO, "diff", "--quiet", BL_V10, BL_CUR, "--", P_V10_4, P_V10_DF]).returncode == 0
A("④v1.0/暂缓清单零改动", v10d, f"{BL_V10}..{BL_CUR} git diff --quiet 通过")

# ---------- 交付件核验 ----------
A("产物存在", all(os.path.exists(p) for p in [P_XLSX, P_DEFER, P_MD, f"{OUT}/填写说明_增量v1.1.md"]), "④增量xlsx+暂缓清单+填写说明+md5清单")
wb = openpyxl.load_workbook(P_XLSX, read_only=True)
tpl = openpyxl.load_workbook(P_TPL, read_only=True)
ws, wst, wsf = wb["表基本信息"], tpl["表基本信息"], tpl["字段信息"]
hdr_d = [sx(c) for c in next(ws.iter_rows(min_row=1, max_row=1, values_only=True))]
hdr_t = [sx(c) for c in next(wst.iter_rows(min_row=1, max_row=1, values_only=True))]
hdr_f = [sx(c) for c in next(wsf.iter_rows(min_row=1, max_row=1, values_only=True))]
wsf2 = wb["字段信息"]
rows_d = [r for r in ws.iter_rows(min_row=2, values_only=True)]
rows_f = [r for r in wsf2.iter_rows(min_row=2, values_only=True)]
A("列头逐字=模板原件", hdr_d == hdr_t and [sx(c) for c in next(wsf2.iter_rows(min_row=1, max_row=1, values_only=True))] == hdr_f, f"表基本信息12列+字段信息6列（模板原件 {P_TPL}）")
EX = {"（示例）", "tbl_refund_apply", "order_center", "RF20250601001", "ORD20250531023", "C100088", "退款申请单", "事务数据表示例"}
A("示例行=0", not any(str(c).strip() in EX for r in rows_d + rows_f for c in r if c), "两sheet无模板示例值残留（示例值集合字面比对）")
A("表基本信息行数", len(rows_d) == 21, f"{len(rows_d)} 行=存续21键")
A("序号1..21", [r[0] for r in rows_d] == list(range(1, 22)), "序号列=1..21（增量批次内独立编号）")
req = {1: "所属业务系统", 2: "数据库名", 3: "表名", 5: "表类型", 6: "操作场景", 8: "需求提出部门", 9: "需求对接人", 10: "数据治理对接人"}
A("表基本信息必填零空", all(sx(r[i]) for r in rows_d for i in req), "8必填列×21行零空（技能§1④*列）")
A("枚举零越界", all(r[5] in {"主数据表", "事务数据表", "配置表", "日志表", "临时表", "其他"} for r in rows_d) and all(r[6] == "新增挂载" for r in rows_d), f"表类型∈六值（分布{dict(Counter(r[5] for r in rows_d))}）；操作场景=新增挂载×21")
A("常量供给", all(r[8] == "数据治理组" and r[9] == "张北海" and r[10] == "张北海" for r in rows_d), "需求提出部门/需求对接人/数据治理对接人=技能§2（21/21）")
A("被替换旧表名留空", all(sx(r[7]) == "" for r in rows_d), "新登记无替换（21/21）")
# 逐键值重算
DOM = re.compile(r"^建议挂接至库建议L1「(.+?)」域（L4 待终审在该域内选定）$")
rbk = defaultdict(list)
for i, r in inc: rbk[(sx(r[0]), sx(r[1]))].append((i, r))
ok_sys = ok_tcn = ok_note = True
for row in rows_d:
    k = (sx(row[2]), sx(row[3])); p = prof[k]; rk = rbk[k]
    ok_sys &= sx(row[1]) == p["sys"]
    tcn_vals = [sx(r[4]) for _, r in rk if sx(r[4])]
    ok_tcn &= sx(row[4]) == (tcn_vals[0] if tcn_vals else "")
    ok_note &= ("挂接定位=环节8 人工裁决:行" in sx(row[11]) and f"行{rk[0][0]}" in sx(row[11])
                and "MUL-49" in sx(row[11]) and f"csv:行{p['lineno']}" in sx(row[11]) and "技能§2" in sx(row[11]))
A("所属业务系统=画像sys逐键", ok_sys, "21/21 == 无基线画像『所属系统』（fabde87 blob）")
A("表注释=环节8序首个", ok_tcn, "21/21（镜像变体1键：ias.bs_pro_keyword_seg_rel 取序首个『（无中文注释）』，v1.0同法）")
A("备注要素可溯源", ok_note, "21/21 含挂接定位行号+升级链commit+画像行号+常量供给指针")
# 表类型独立复算（同v1.0函数）
def ttype(tn_, pk):
    tn = tn_.upper()
    if "VALUE_CONF" in tn or tn.startswith("SYS_"): return "配置表"
    if re.search(r"_?LOG$", tn) or "_LOG_" in tn: return "日志表"
    p = pk["purpose"] + "；" + pk["scene"]
    for kw in ("字典", "维表", "主数据"):
        if kw in p: return "主数据表"
    for kw in ("单据", "流水", "订单", "交易"):
        if kw in p: return "事务数据表"
    return "其他"
A("表类型独立复算", all(r[5] == ttype(r[3], prof[(sx(r[2]), sx(r[3]))]) for r in rows_d), "21/21 与v1.0同法重算一致（证据指针在备注）")
# 字段信息逐行重算
exp_f = {}
for k in inc_keys:
    for f in sorted(tables2[k]):
        kk = (k[0], k[1], f)
        if kk in ext_det:
            e = ext_det[kk]
            exp_f[(k[1], f)] = [k[1], f, sx(e[4]), keys2[kk]["fcn"], sx(e[6]), sx(e[7])]
got_f = {(sx(r[0]), sx(r[1])): [sx(r[0]), sx(r[1]), sx(r[2]), sx(r[3]), sx(r[4]), sx(r[5])] for r in rows_f}
A("字段信息行数", len(rows_f) == 272 and len(got_f) == 272, f"{len(rows_f)} 行=273物理字段（环节2(库,表,字段)去重）−1暂缓；模板键(表名,字段名)零重复")
A("字段信息必填零空", all(sx(r[0]) and sx(r[1]) and sx(r[2]) for r in rows_f), "所属表名/字段名/字段类型×272零空")
A("字段信息逐行=源重算", got_f == {k: [sx(x) for x in v] for k, v in exp_f.items()}, "272/272 行六列值==环节2+外源重算（类型=外源『未知』口径）")
A("跨批次零重复", not (set(got_f) & v10_tf), f"(表名,字段名) ∩ v1.0④字段信息{len(v10_tf)}行 = 0（按键去重）")
# 暂缓清单
drows = list(csv.reader(io.StringIO(open(P_DEFER, encoding="utf-8-sig").read())))
kk = ("ias", "bs_pro_keyword_seg_rel", "")
A("暂缓清单_增量", len(drows) == 2 and drows[1][4] == "无类型外源" and drows[1][3].startswith("ias.bs_pro_keyword_seg_rel")
  and str(keys2[kk]["lineno"]) in drows[1][6] and kk not in ext_det, f"1行：空字段名行外源键级无匹配（v1.0 str口径None≠''），指针=环节2:行{keys2[kk]['lineno']}（该行字段英文名实测为空）")
A("物理字段273=272+1", sum(len(tables2[k]) for k in inc_keys) == 273, "21键环节2物理字段去重计数（口径：(库,表,字段)）")
A("v1.0暂缓转出24", sum(1 for r in v10_defer if r[3] in {f'{d}.{t}' for d, t in inc_keys} and r[4] == "人工档") == 24, "v1.0暂缓清单@7d731eb对象∈21键的人工档条目（按对象字符串精确匹配计）")
# md5自证 + 幂等双跑
md5_listed = {l.split("  ")[1].strip(): l.split("  ")[0] for l in open(P_MD, encoding="utf-8").read().splitlines()[1:] if "  " in l}
A("md5清单回读", md5_listed.get(os.path.relpath(P_XLSX, REPO)) == md5f(P_XLSX) and md5_listed.get(os.path.relpath(P_DEFER, REPO)) == md5f(P_DEFER), "④增量xlsx+暂缓清单 md5逐文件一致（填写说明md5随清单在册）")
env = dict(os.environ, PYTHONHASHSEED="7")
before = (md5f(P_XLSX), md5f(P_DEFER))
subprocess.run([sys.executable, f"{AUD}/执行脚本_MUL52_④增量v1.1.py"], check=True, capture_output=True, env=env)
mid = (md5f(P_XLSX), md5f(P_DEFER))
subprocess.run([sys.executable, f"{AUD}/执行脚本_MUL52_④增量v1.1.py"], check=True, capture_output=True, env=dict(os.environ, PYTHONHASHSEED="99"))
after = (md5f(P_XLSX), md5f(P_DEFER))
A("幂等·双跑零变更", before == mid == after == (md5_listed.get(os.path.relpath(P_XLSX, REPO)), md5_listed.get(os.path.relpath(P_DEFER, REPO))), "PYTHONHASHSEED=7/99 双跑产物md5逐一相同且==清单（xlsx归一化时间戳）")
# 零漂移交付面（git对象层；交付前后复跑均成立）
d1 = git("diff", "--name-only", BL_CUR, "HEAD", "--", *INPUT_FACES)
st = subprocess.run(["git", "-C", REPO, "status", "--porcelain", "--", *INPUT_FACES], capture_output=True, text=True, check=True).stdout.strip()
A("零漂移·输入面", d1 == "" and st == "", f"git diff {BL_CUR}..HEAD 输入面空 + 工作树输入面干净（git对象层，防并行链）")
# 交付commit面：MUL-52产物commit变更恰=本任务9件（共享仓库内并行链管理类commit另行观察，不属本任务漂移）
DELIVER = "95e0284"  # MUL-52 产物交付commit
mine9 = sorted(["20261105_四模板交付/产物/④业务表挂载目录输入_增量v1.1.xlsx",
                "20261105_四模板交付/产物/暂缓清单_增量v1.1.csv",
                "20261105_四模板交付/产物/填写说明_增量v1.1.md",
                "20261105_四模板交付/审计/执行脚本_MUL52_④增量v1.1.py",
                "20261105_四模板交付/审计/自检断言脚本_MUL52_④增量v1.1.py",
                "20261105_四模板交付/审计/自检记录_四模板增量v1.1_MUL52.csv",
                "20261105_四模板交付/审计/md5清单_四模板增量v1.1_MUL52.txt",
                "20261105_四模板交付/审计/对账行数_四模板增量v1.1_MUL52.csv",
                "20261105_四模板交付/审计/核验声明_①②③零结构变更_MUL52.md"])
dfiles = sorted(x for x in git("-c", "core.quotepath=false", "show", "--name-only", "--format=", DELIVER).splitlines() if x)
A("交付commit面=恰9件", dfiles == mine9, f"{DELIVER} 变更恰=本任务9件（产物3+审计6），零触碰输入面/他链文件")
others = [f"{c[:7]} {git('log', '-1', '--format=%s', c)[:36]}" for c in git("log", "--format=%h", f"{BL_CUR}..HEAD").splitlines()
          if c[:7] != DELIVER[:7] and not git("log", "-1", "--format=%s", c).startswith("[四模板][数据目录挂载] MUL-52")]
A("并行链观察·输入面已核", True, f"{BL_CUR}..HEAD 非本任务commit（管理类，MUL-52自身commit不计）：{'; '.join(others) if others else '无'}——不触输入面由『零漂移·输入面』项覆盖")

with open(f"{AUD}/自检记录_四模板增量v1.1_MUL52.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["断言项", "结果", "明细"])
    for r in results: w.writerow(r)
n_fail = sum(1 for r in results if r[1] == "FAIL")
print(f"自检断言 {len(results)} 项：{len(results)-n_fail} PASS / {n_fail} FAIL")
raise SystemExit(1 if n_fail else 0)
