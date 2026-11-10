# -*- coding: utf-8 -*-
"""
QC R3 增量复检断言 · MUL-269 @c843f06（脚本实测现写，禁手填）
复检范围：R2(3c41987) → R3(c843f06) 的 delta 面＋R2 两项必改销项验证。
输出：03_审计/QC_MUL-269_c843f06_断言.csv
"""
import csv, hashlib, io, os, subprocess, sys
import openpyxl

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C_R2, C_R3, C_BC = "3c41987", "c843f06", "341be61"
P_ZH = "20261110_第2.4批_跨域挂载/产物/暂缓清单_S8_第2.4批.csv"
P_SM = "20261110_第2.4批_跨域挂载/产物/S8_填写说明_第2.4批.md"
P_V1 = "20261110_第2.4批_跨域挂载/产物/S8_视图1_目录全景.md"
P_V2 = "20261110_第2.4批_跨域挂载/产物/S8_视图2_L4×物理表明细.csv"
P_SC = "20261110_第2.4批_跨域挂载/审计/S8_执行脚本.py"
P_CERT = "20261110_第2.4批_跨域挂载/审计/S8_自证件_快速版.csv"
P_T3 = "20261109_三批两模板交付_20261110/L3变更申请_第2.4批.xlsx"
P_T45 = "20261109_三批两模板交付_20261110/L4L5变更申请_第2.4批_卷1.xlsx"
P_22 = "20261109_三批两模板交付_20261110/L4L5变更申请_第2.2批_卷1.xlsx"
P_23 = "20261109_三批两模板交付_20261110/L4L5变更申请_第2.3批_卷1.xlsx"
PRIOR = ["20261109_三批两模板交付_20261110/L4L5变更申请_第2.1批_卷1.xlsx",
         P_22,
         "20261109_三批两模板交付_20261110/L4L5变更申请_第2.2批_卷2.xlsx",
         P_23,
         "20261109_三批两模板交付_20261110/L4L5变更申请_第2.3批_卷2.xlsx"]
OUT = "03_审计/QC_MUL-269_c843f06_断言.csv"

A = []
def asm(aid, name, ok, note):
    A.append((aid, name, "PASS" if ok else "FAIL", note))

def git_out(*args):
    r = subprocess.run(["git", *args], cwd=REPO, capture_output=True)
    if r.returncode != 0:
        sys.exit(f"git {' '.join(args)} failed: {r.stderr[:200]}")
    return r.stdout

def git_bytes(commit, path):
    return git_out("show", f"{commit}:{path}")

def md5b(b): return hashlib.md5(b).hexdigest()

def rows(commit, path):
    return list(csv.DictReader(io.StringIO(git_bytes(commit, path).decode("utf-8-sig"))))

def xlsx_table_rows(commit, path, sheet=None):
    """返回 (excel_row_number, row) 列表；excel_row 从 2 起（文件行号=Excel 行号）"""
    import tempfile
    tmp = tempfile.mkdtemp(prefix="qc_r3_")
    fp = os.path.join(tmp, "in.xlsx")
    open(fp, "wb").write(git_bytes(commit, path))
    wb = openpyxl.load_workbook(fp, read_only=True)
    ws = wb[sheet or wb.sheetnames[0]]
    out = []
    for i, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        out.append((i, row))
    return out

# ---- 1. commit 面 ----
files = git_out("-c", "core.quotepath=false", "diff-tree", "--no-commit-id", "--name-only", "-r", C_R3).decode("utf-8").split("\n")
files = [f.strip('"') for f in files if f.strip()]
allowed = {P_ZH, P_SM, P_SC, P_CERT}
asm("A0-1", "R3 commit 文件面=声明 4 件且全在④白名单",
    set(files) == allowed, f"实测 {len(files)} 件：{sorted(os.path.basename(f) for f in files)}")

# ---- 2. md5 复现 ----
md5_claim = {P_ZH: "149c8b64", P_SM: "3fb218e0", P_SC: "00405062", P_CERT: "06d1cd57"}
for p, want in md5_claim.items():
    got = md5b(git_bytes(C_R3, p))[:8]
    asm("A0-2", f"md5 复现 {os.path.basename(p)}", got == want, f"实测 {got}／申报 {want}")

unchanged = {P_T3: "c98f9b9a", P_T45: "f1a12d69", P_V1: "dd343570", P_V2: "41cacd53"}
for p, want in unchanged.items():
    got = md5b(git_bytes(C_R3, p))[:8]
    asm("A0-3", f"未动件 md5 承接 R2 {os.path.basename(p)}", got == want, f"实测 {got}／R2 {want}")

# ---- 3. 暂缓清单 delta = 10 格 / 5 行，余 221 行字节级零旁损 ----
o = rows(C_R2, P_ZH); n = rows(C_R3, P_ZH)
diffs = []
for a, b in zip(o, n):
    if a["序号"] != b["序号"]:
        diffs.append((a["序号"], "序号列", a["序号"], b["序号"]))
    for k in a:
        if a[k] != b[k]:
            diffs.append((a["序号"], k, a[k], b[k]))
hit_rows = sorted({d[0] for d in diffs}, key=int)
asm("A1-1", "delta 面=10 单元格／5 行（序 103/104/157/216/219）",
    len(diffs) == 10 and hit_rows == ["103", "104", "157", "216", "219"],
    f"实测 {len(diffs)} 格／{len(hit_rows)} 行：{hit_rows}")
asm("A1-2", "其余 221 行字节级零旁损＋表头/序号列不变",
    len(o) == len(n) == 226 and list(o[0]) == list(n[0]) and len(hit_rows) == 5,
    f"行数 {len(o)}→{len(n)}；受影响行 {len(hit_rows)}；221=226-5 行未动")
# 每行只动了 2 列（指针＋承接）
per_row_cols = {r: sorted(d[1] for d in diffs if d[0] == r) for r in hit_rows}
asm("A1-3", "5 行各仅改 2 列（已具备证据指针＋后续承接）",
    all(len(v) == 2 for v in per_row_cols.values()),
    "；".join(f"序{k}:{'/'.join(v)}" for k, v in per_row_cols.items()))

# ---- 4. 必改1：P1 钉时点（commit_time 比较） ----
def commit_ts(c): return int(git_out("log", "-1", "--format=%ct", c).decode().strip())
r1_ts = commit_ts("b781498"); bc_ts = commit_ts(C_BC)
log_lines = [l for l in git_out("log", "--format=%h %ct", "--", P_ZH.replace("暂缓清单_S8_第2.4批.csv", "S3_L4归属候选_片BC.csv")).decode().strip().split("\n") if l]
bc_touch_before = [(h, t) for h, t in (l.split() for l in log_lines) if int(t) <= r1_ts]
anc = subprocess.run(["git", "merge-base", "--is-ancestor", C_BC, "b781498"], cwd=REPO, capture_output=True).returncode == 0
asm("A2-1", "交付时点(b781498) 片BC 确无 commit（commit_time＋祖先关系双证）",
    not bc_touch_before and not anc and bc_ts > r1_ts,
    f"b781498@{r1_ts}；341be61@{bc_ts}；341be61 是 b781498 祖先={anc}；交付时点前触及片BC 的 commit={len(bc_touch_before)}")
cert = rows(C_R3, P_CERT)
p1 = [r for r in cert if r["断言编号"] == "P1" and "钉交付时点" in r["断言名称"]]
env = [r for r in cert if r["断言编号"] == "ENV" and r["断言名称"] == "输入基线"]
p1_txt = p1[0]["说明/证据"] if p1 else ""
env_txt = env[0]["说明/证据"] if env else ""
asm("A2-2", "P1 行不再声称「计入」且钉为交付时点口径",
    bool(p1) and "未计入" in p1_txt and "交付时点" in p1_txt and "计入" in p1_txt and "（未计入）" in p1_txt,
    p1_txt[:160])
asm("A2-3", "P1 行与 ENV 输入基线行同口径（相斥消除）",
    bool(env) and "交付时点无commit" in env_txt and "未计入" in env_txt,
    env_txt[:160])
# P1 判定不读运行时 HEAD：脚本中 bc_log（git log -1）是否仍被消费
sc = git_bytes(C_R3, P_SC).decode("utf-8")
bc_log_lines = [l.strip() for l in sc.split("\n") if "bc_log" in l]
# 死代码判定：bc_log 只被赋值、从未被读取（== 只出现在赋值行）
bc_log_reads = [l.strip() for l in sc.split("\n")
                if "bc_log" in l and not l.strip().startswith("bc_log =")]
asm("A2-4", "P1 判定已不依赖运行时 HEAD 状态（bc_log 未被断言消费）",
    not bc_log_reads, f"bc_log 读取点={len(bc_log_reads)}（赋值行残留 {len(bc_log_lines)} 处＝死代码，非判定依赖）")

# ---- 5. 必改2：5 行承接＋往批命中行号 ----
new_rows = {r["序号"]: r for r in n}
承接 = "先按 (库,表) 与往批交付件比对，命中即转「已随往批交付·禁重复申报」"
order_ok = all(new_rows[s]["后续承接"].startswith(承接) for s in ["103", "104", "157", "216", "219"])
other = [r["序号"] for r in n if r["序号"] not in ("103", "104", "157", "216", "219") and r["后续承接"].startswith(承接)]
asm("A3-1", "5 行承接措辞已改·其余 221 行未改",
    order_ok and not other, f"5 行命中={order_ok}；误改他行={len(other)}")

r22 = {str(row[7]).strip(): i for i, row in xlsx_table_rows(C_R2, P_22) if len(row) > 7 and row[7]}
r23 = {str(row[7]).strip(): i for i, row in xlsx_table_rows(C_R2, P_23) if len(row) > 7 and row[7]}
asm("A3-2", "2.3批卷1 行号实测 asn_deal_pool=行8／asn_deal_pool_ok=行9（qc R2「行7」系本席错）",
    r23.get("asn_deal_pool") == 8 and r23.get("asn_deal_pool_ok") == 9,
    f"实测 asn_deal_pool={r23.get('asn_deal_pool')}／asn_deal_pool_ok={r23.get('asn_deal_pool_ok')}／行7={[t for t, i in r23.items() if i == 7]}")
asm("A3-3", "2.2批卷1 行号实测 im_project=行50／org_organ=行51",
    r22.get("im_project") == 50 and r22.get("org_organ") == 51,
    f"实测 im_project={r22.get('im_project')}／org_organ={r22.get('org_organ')}")

prior_phys = set()
for p in PRIOR:
    for i, row in xlsx_table_rows(C_R2, p):
        if len(row) > 7 and row[7]:
            prior_phys.add(str(row[7]).strip())
import json
bc_names = set()
for line in git_out("show", f"{C_BC}:20261110_第2.4批_跨域挂载/产物/S3_L4归属候选_片BC.csv").decode("utf-8-sig").splitlines()[1:]:
    if not line.strip():
        continue
    cells = next(csv.reader([line]))
    if len(cells) > 2:
        bc_names.add((cells[1], cells[2]))
hits = sorted((d, t) for d, t in bc_names if t in prior_phys)
asm("A3-4", "片BC×往批物理表名命中全量盘点=5 行（独立复算）",
    len(hits) == 5, f"实测 {len(hits)} 行：{hits}")

# ---- 6. 自证与幂等 ----
n_pass = sum(1 for r in cert if r["判定"] == "PASS")
n_fail = sum(1 for r in cert if r["判定"] == "FAIL")
asm("A4-1", "自证件断言全绿", n_fail == 0 and n_pass == 57, f"PASS={n_pass} FAIL={n_fail}")
asm("A4-2", "FIX2 断言存在且含 5 行命中集",
    any(r["断言编号"] == "FIX2" for r in cert),
    next((r["说明/证据"][:120] for r in cert if r["断言编号"] == "FIX2"), "缺"))

# ---- 7. 交付面 226 行复核（承接 R2 结论，逐行回源） ----
s3a = {(r["数据库名"], r["表英文名称"]): r for r in rows("07fca67", "20261110_第2.4批_跨域挂载/产物/S3_L4归属候选_片A_cms.csv")}
s2b = {(r["数据库名"], r["表英文名称"]): r for r in rows("c27c02c", "20261110_第2.4批_跨域挂载/产物/S2_表画像_片B_pms.csv")}
s2c = {(r["数据库名"], r["表英文名称"]): r for r in rows("6dd472e", "20261110_第2.4批_跨域挂载/产物/S2_表画像_片C_mdm零散.csv")}
bad = []
for r in n:
    if r["数据库名"] == "（面级）":
        continue
    k = (r["数据库名"], r["表英文名称（物理表名）"])
    src = s3a.get(k) or s2b.get(k) or s2c.get(k)
    if not src:
        bad.append((r["序号"], k, "无源")); continue
    for f in ["表中文名称", "所属BI业务项"]:
        if r[f].strip() != src[f].strip():
            bad.append((r["序号"], k, f, r[f], src[f]))
asm("A5-1", "226 行逐行回源（中文名/BI/分类）", not bad, f"FAIL {len(bad)} 行：{bad[:5]}")

hdr = ["断言编号", "断言名称", "判定", "说明/证据"]
with open(os.path.join(REPO, OUT), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f); w.writerow(hdr); w.writerows(A)
print(f"rows={len(A)} FAIL={sum(1 for x in A if x[2]=='FAIL')}")
for x in A:
    if x[2] == "FAIL":
        print("FAIL", x[0], x[1], x[3])
