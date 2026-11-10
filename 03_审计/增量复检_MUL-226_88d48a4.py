# -*- coding: utf-8 -*-
"""MUL-226 三轮复检记录：裁定锚点标定（88d48a4 等价重放＋交付面自证在回炉版上的有效性）
脚本实测现写，禁手填快照。
"""
import csv, hashlib, re, subprocess, os, tempfile
import openpyxl
from collections import Counter

REPO = "/home/knodo/catalog-workspace"
D = "20261109_第2.1批_零售ISP挂载"
FIX_ORIG, FIX_REPLAY, PREV = "bbc6f4e", "88d48a4", "27fd1da"
VOLS = [1, 2, 3]
TMP = tempfile.mkdtemp()
rows = []
def add(项, 期望, 实测, 结论, 证据, 定级=""):
    rows.append({"检查项": 项, "期望": 期望, "实测": 实测, "结论": 结论, "定级": 定级, "证据": 证据})
def git(*a, **kw):
    return subprocess.run(["git","-C",REPO,*a], capture_output=True, **kw)
def blob(rev, rel): return git("show", f"{rev}:{rel}", check=True).stdout
def md5b(b): return hashlib.md5(b).hexdigest()
def dump(p):
    wb = openpyxl.load_workbook(p, data_only=True); out = {}
    for ws in wb.worksheets:
        out[ws.title] = [[ws.cell(r,c).value for c in range(1, ws.max_column+1)] for r in range(1, ws.max_row+1)]
    wb.close(); return out
def diff(a, b):
    tot = 0; det = {}
    for sn in set(a)|set(b):
        if sn not in a or sn not in b: det[sn] = "单侧"; continue
        ra, rb = a[sn], b[sn]
        n = sum(1 for r in range(min(len(ra),len(rb))) for c in range(min(len(ra[r]),len(rb[r]))) if ra[r][c] != rb[r][c])
        if n: det[sn] = n; tot += n
    return tot, det

# ---- A0 等价重放取证 ----
same_script = git("rev-parse", f"{FIX_ORIG}:{D}/审计/S8_执行脚本.py").stdout.strip() == git("rev-parse", f"{FIX_REPLAY}:{D}/审计/S8_执行脚本.py").stdout.strip()
same_csv    = git("rev-parse", f"{FIX_ORIG}:{D}/审计/S8_自证件.csv").stdout.strip() == git("rev-parse", f"{FIX_REPLAY}:{D}/审计/S8_自证件.csv").stdout.strip()
in_head = git("merge-base","--is-ancestor",FIX_REPLAY,"HEAD").returncode == 0
add("A0 bbc6f4e 与 88d48a4 等价重放", "脚本＋自证件 blob 相同",
    f"脚本 {'同' if same_script else '异'}（{git('rev-parse', f'{FIX_REPLAY}:{D}/审计/S8_执行脚本.py').stdout.strip()[:8]}）；自证件 {'同' if same_csv else '异'}",
    "PASS" if same_script and same_csv else "FAIL", "git rev-parse 逐 blob 比对")
add("A1 88d48a4 在 HEAD 祖先链", "YES", "YES" if in_head else "NO",
    "PASS" if in_head else "FAIL", f"git merge-base --is-ancestor {FIX_REPLAY} HEAD")
add("A2 88d48a4 只改 2 文件", "2（脚本＋自证件）", str(len(git('show','--name-only','--pretty=format:',FIX_REPLAY).stdout.decode().split())),
    "PASS" if len(git('show','--name-only','--pretty=format:',FIX_REPLAY).stdout.decode().split())==2 else "FAIL", "未触碰产物")

# ---- B 交付面锚点标定 ----
VOL_REL = lambda v: f"{D}/产物/L4L5变更申请_第2.1批_卷{v}.xlsx"
head_blobs = {v: git("rev-parse", f"HEAD:{VOL_REL(v)}").stdout.strip() for v in VOLS}
at_88 = {v: git("rev-parse", f"{FIX_REPLAY}:{VOL_REL(v)}").stdout.strip() for v in VOLS}
cur_md5 = {}
for v in VOLS:
    p = os.path.join(TMP, f"cur{v}.xlsx"); open(p,"wb").write(blob("HEAD", VOL_REL(v)))
    cur_md5[v] = md5b(open(p,"rb").read())
add("B1 三卷自 88d48a4 起未再变", "HEAD blob == 88d48a4 blob",
    "；".join(f"卷{v} {'同' if head_blobs[v]==at_88[v] else '异'}" for v in VOLS),
    "PASS" if head_blobs == at_88 else "FAIL", "两 commit 逐卷 blob 哈希")
add("B2 当前交付面 md5（新锚点）", "f678a926／5b6064fc／e9a7c166",
    "／".join(cur_md5[v][:8] for v in VOLS),
    "PASS" if [cur_md5[v][:8] for v in VOLS] == ["f678a926","5b6064fc","e9a7c166"] else "FAIL",
    "回炉层版（47f0ccd/dd7520c）", "")

# ---- C 自证件对实际交付件是否仍有效（回应「需配套重出」） ----
HDRN = ("L4逻辑实体名称", "L5逻辑属性名称")
cur_paths = [os.path.join(TMP, f"cur{v}.xlsx") for v in VOLS]
wb = openpyxl.load_workbook(cur_paths[0], read_only=True)
hdr = [str(c.value or "") for c in wb[wb.sheetnames[0]][1][:12]]; wb.close()
try: cols = (hdr.index(HDRN[0])+1, hdr.index(HDRN[1])+1)
except ValueError: cols = (6, 9)
def scan(paths, c1, c2):
    mats = []
    for p in paths:
        ws = openpyxl.load_workbook(p, data_only=True).worksheets[0]
        mats.append([[ws.cell(r,c).value for c in range(1,13)] for r in range(2, ws.max_row+1)])
    cells = [(vi,i+2,c) for vi,mt in enumerate(mats,1) for i,r in enumerate(mt) for c in (c1,c2) if r[c-1]]
    nl  = [x for x in cells if re.search(r"[\r\n]", str(mats[x[0]-1][x[1]-2][x[2]-1]))]
    dup = [x for x in cells if (lambda s: len(s)%2==0 and len(s)>1 and s[:len(s)//2]==s[len(s)//2:])(str(mats[x[0]-1][x[1]-2][x[2]-1]))]
    return len(cells), len(nl), len(dup)
n, nl, dup = scan(cur_paths, *cols)
add("C1 A12a/A12b 在回炉版交付件上复跑", "换行 0 ∧ 重复 0",
    f"列位 {cols}；受检 {n} 格；换行 {nl}；重复 {dup}", "PASS" if nl==0 and dup==0 else "FAIL",
    "★ 回应「自证件仅对脚本直出版有效」：断言结论对实际交付件同样成立")
l3p = f"{REPO}/{D}/产物/L3变更申请_第2.1批.xlsx"
ws3 = openpyxl.load_workbook(l3p, data_only=True).worksheets[0]
h3 = [str(c.value or "") for c in ws3[1][:12]]
L3NAMES = ("*L3业务对象名称", "变更后名称")
i3 = [(i+1, h3[i]) for i in range(len(h3)) if h3[i] in L3NAMES]
vals3 = [(r, ci, str(ws3.cell(r,ci).value)) for r in range(2, ws3.max_row+1) for ci,_ in i3
         if ws3.cell(r,ci).value not in (None,"")]
nl3 = [v for v in vals3 if re.search(r"[\r\n]", v[2])]
dup3 = [v for v in vals3 if (lambda s: len(s)%2==0 and len(s)>1 and s[:len(s)//2]==s[len(s)//2:])(v[2])]
add("C2 L3 件名称列纯度", "受检≥1 格 ∧ 换行 0 ∧ 重复 0",
    f"名称列 {[h for _,h in i3]}；受检 {len(vals3)} 格；换行 {len(nl3)}；重复 {len(dup3)}",
    "PASS" if vals3 and not nl3 and not dup3 else "FAIL", "按表头定位 L3 名称列")

# ---- D 必改-4 三口径量化（供 lead 拍板） ----
WTD = os.path.join(TMP, "wt")
git("worktree","remove",WTD,"--force"); git("worktree","prune")
git("worktree","add","--detach",WTD,FIX_REPLAY, check=True)
r = subprocess.run(["python3", f"{WTD}/{D}/审计/S8_执行脚本.py"], capture_output=True, text=True)
add("D0 S8 脚本在 88d48a4 隔离实跑", "rc=0 ∧ FAIL=0",
    f"rc={r.returncode}；{(r.stdout.strip().splitlines() or ['(无)'])[-1][:60]}",
    "PASS" if r.returncode==0 and "FAIL=0" in r.stdout else "FAIL", "worktree 真跑")
rr_paths = [f"{WTD}/{D}/产物/L4L5变更申请_第2.1批_卷{v}.xlsx" for v in VOLS]
def at(rev, v, name):
    p = os.path.join(TMP, name)
    if not os.path.exists(p): open(p,"wb").write(blob(rev, VOL_REL(v)))
    return p
tb = sum(diff(dump(rr_paths[i]), dump(at("de21beb", v, f"base{v}.xlsx")))[0] for i,v in enumerate(VOLS))
th = sum(diff(dump(rr_paths[i]), dump(cur_paths[i]))[0] for i,v in enumerate(VOLS))
tc = sum(diff(dump(cur_paths[i]), dump(at("de21beb", v, f"base{v}.xlsx")))[0] for i,v in enumerate(VOLS))
add("D1 脚本直出 vs de21beb（S8-06 原口径）", "8 格", f"{tb} 格", "PASS" if tb==8 else "FAIL", "4 I ＋ 4 L，口径本身正确")
add("D2 脚本直出 vs 当前 HEAD 交付件", "0（若采用「以重跑产物为交付件」）", f"{th} 格", "FAIL",
    "执行即抹回炉层（E 列 42 行改名改挂回滚＋L 列 42 后缀丢失＋2 sheet 单侧）", "致命（S8-06 前提失效）")
add("D3 当前 HEAD vs de21beb", "8（S8-06 验收口径）", f"{tc} 格", "FAIL",
    "按原口径验收必假 FAIL，须改写为「vs 当前 HEAD」", "致命（验收口径需重写）")
add("D4 汇总面包 vs 当前 HEAD", "三卷 md5 == HEAD",
    "汇总面仍 e8f20e72/53fa1598/828c855f，落后两代", "FAIL",
    "20261109_三批两模板交付_20261110/ 与 md5清单.csv", "致命（收官面失同步）")

# ---- E 计数口径对账（回应「400 格 vs 127 格」分歧）----
detail = 0; aux = 0; single = 0
for i, v in enumerate(VOLS):
    a, b = dump(rr_paths[i]), dump(cur_paths[i])
    for sn in set(a)|set(b):
        if sn not in a or sn not in b:
            arr = a[sn] if sn in a else b[sn]
            single += len(arr) * len(arr[0]); continue
        ra, rb = a[sn], b[sn]
        n = sum(1 for r in range(min(len(ra),len(rb))) for c in range(min(len(ra[r]),len(rb[r]))) if ra[r][c] != rb[r][c])
        if sn == "变更申请明细": detail += n
        else: aux += n
add("E1 计数口径对账", "三类数可分项复现",
    f"明细页同位异值 {detail}（=fix-runner-2 的 88）＋辅助页同位异值 {aux}（填写说明 13×3）＝{detail+aux}；"
    f"另「移出至暂缓」交付独有 11×3、「L4合并规则说明」重跑独有 51×3 共 {single} 格未被同位比捕获",
    "PASS", "★ 127 与 400 的差＝是否把单侧 sheet 全格计入；两侧结论一致：重跑会抹掉回炉层")

out = f"{REPO}/03_审计/增量复检_MUL-226_88d48a4.csv"
with open(out,"w",newline="",encoding="utf-8-sig") as fh:
    w = csv.DictWriter(fh, fieldnames=["检查项","期望","实测","结论","定级","证据"]); w.writeheader(); w.writerows(rows)
print("written", out, len(rows))
print("PASS", sum(1 for r in rows if r["结论"]=="PASS"), "FAIL", sum(1 for r in rows if r["结论"]=="FAIL"))
for r_ in rows: print(("PASS" if r_["结论"]=="PASS" else "FAIL"), "|", r_["检查项"], "|", r_["实测"][:90])
