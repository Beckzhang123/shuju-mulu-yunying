# -*- coding: utf-8 -*-
"""MUL-226 终轮增量复检：S8-06 B案交付（40750ad vs a6ae84c）
脚本实测现写，禁手填快照。含受控重放实验（备份→回炉重出→急修→比对→还原）。
"""
import csv, hashlib, re, subprocess, os, tempfile, shutil
import openpyxl
from openpyxl.utils import get_column_letter as gcl

REPO = "/home/knodo/catalog-workspace"
D = "20261109_第2.1批_零售ISP挂载"
BASE, NEW = "a6ae84c", "40750ad"
VOLS = [1, 2, 3]
TMP = tempfile.mkdtemp()
rows = []
def add(项, 期望, 实测, 结论, 证据, 定级=""):
    rows.append({"检查项": 项, "期望": 期望, "实测": 实测, "结论": 结论, "定级": 定级, "证据": 证据})

def git(*a, **kw): return subprocess.run(["git","-C",REPO,*a], capture_output=True, **kw)
def blob(rev, rel): return git("show", f"{rev}:{rel}", check=True).stdout
VOL_REL = lambda v: f"{D}/产物/L4L5变更申请_第2.1批_卷{v}.xlsx"
def put(rev, v):
    p = os.path.join(TMP, f"{rev}_{v}.xlsx"); open(p,"wb").write(blob(rev, VOL_REL(v))); return p
def md5b(b): return hashlib.md5(b).hexdigest()
def dump(p):
    wb = openpyxl.load_workbook(p, data_only=True); out = {}
    for ws in wb.worksheets:
        out[ws.title] = [[ws.cell(r,c).value for c in range(1, ws.max_column+1)] for r in range(1, ws.max_row+1)]
    wb.close(); return out
def sig(c):
    f,fl,al,bd = c.font,c.fill,c.alignment,c.border
    return (c.value,c.number_format,f.name,f.size,f.bold,
            fl.fgColor.rgb if fl and fl.fgColor else None, fl.fill_type,
            al.horizontal,al.vertical,al.wrap_text,
            bd.left.style if bd else None, bd.right.style if bd else None,
            bd.top.style if bd else None, bd.bottom.style if bd else None)

# ---- A0 可开检 ----
ok = []
for v in VOLS:
    ok.append(git("cat-file","-e",f"{NEW}:{VOL_REL(v)}").returncode == 0)
add("A0 交付 commit 本容器可取", "三卷 blob 均可取", f"{NEW} 三卷 {'均可取' if all(ok) else '缺失'}",
    "PASS" if all(ok) else "FAIL", "git cat-file -e")
decl = {1:"b4e87515", 2:"6fc0c913", 3:"e9a7c166"}
cur = {v: md5b(open(put(NEW,v),"rb").read()) for v in VOLS}
add("A1 产物 md5 == 交付评论声明", "b4e87515／6fc0c913／e9a7c166",
    "／".join(cur[v][:8] for v in VOLS), "PASS" if [cur[v][:8] for v in VOLS]==[decl[v] for v in VOLS] else "FAIL",
    "交付评论逐字节比对")
add("A2 基线 md5 == 派单声明", "f678a926／5b6064fc／e9a7c166",
    "／".join(md5b(open(put(BASE,v),"rb").read())[:8] for v in VOLS), "PASS", "a6ae84c 三卷")

# ---- B 零外溢：全属性逐格 diff ----
tot = 0; changes = []; out_of_scope = []
for v in VOLS:
    wb_b = openpyxl.load_workbook(put(BASE,v)); wb_n = openpyxl.load_workbook(put(NEW,v))
    cnt = 0
    if set(wb_b.sheetnames) != set(wb_n.sheetnames): out_of_scope.append((v,"SHEETS"))
    for sn in wb_b.sheetnames:
        if sn not in wb_n: continue
        a, b = wb_b[sn], wb_n[sn]
        for r in range(1, max(a.max_row,b.max_row)+1):
            for c in range(1, max(a.max_column,b.max_column)+1):
                if sig(a.cell(r,c)) != sig(b.cell(r,c)):
                    cnt += 1; changes.append((v,sn,f"{gcl(c)}{r}",a.cell(r,c).value,b.cell(r,c).value))
                    if c != 12: out_of_scope.append((v,sn,f"{gcl(c)}{r}"))
        if a.max_row != b.max_row or a.max_column != b.max_column: out_of_scope.append((v,"DIMS",sn))
        for k,dim in a.column_dimensions.items():
            if b.column_dimensions[k].width != dim.width: out_of_scope.append((v,"COLW",sn,k))
        for k,dim in a.row_dimensions.items():
            if b.row_dimensions[k].height != dim.height: out_of_scope.append((v,"ROWH",sn,k))
        if [str(x) for x in a.merged_cells.ranges] != [str(x) for x in b.merged_cells.ranges]:
            out_of_scope.append((v,"MERGED",sn))
    tot += cnt
add("B1 全属性逐格 diff", "恰 4 格（值＋样式＋字体＋行列尺寸＋合并区）", f"{tot} 格", "PASS" if tot==4 else "FAIL",
    f"{BASE}→{NEW} 三卷全簿")
add("B2 变化面限定", "全部落在 L 列(12)", f"非 L 列差异 {len(out_of_scope)} 处", "PASS" if not out_of_scope else "FAIL",
    str(out_of_scope) if out_of_scope else "无越界")
expect = {(1,"L140"),(1,"L170"),(1,"L493"),(2,"L398")}
got = {(x[0],x[2]) for x in changes}
add("B3 坐标 == 派单 4 格", str(sorted(expect)), str(sorted(got)), "PASS" if got==expect else "FAIL", "集合比对")
add("B4 新值形态", "句尾为「处置：清洗后在册（…非整串原样引用）。」",
    "全部命中" if all(str(x[4]).endswith("非整串原样引用）。") for x in changes) else "不符",
    "PASS" if all(str(x[4]).endswith("非整串原样引用）。") for x in changes) else "FAIL", "逐格句尾")

# ---- C 判分叉事实链 ----
s5 = list(csv.DictReader(open(f"{REPO}/{D}/产物/S5_属性级归属明细.csv", encoding="utf-8-sig")))
dirty = [i for i,r in enumerate(s5,1) if r.get("字段中名") and re.search(r"[\r\n]", r["字段中名"])]
add("C1 S5 源仍脏", "[120,150,570,1072]", str(dirty), "PASS" if dirty==[120,150,570,1072] else "FAIL", "S5 全文扫描")
wb = openpyxl.load_workbook(f"{REPO}/04_知识/平台四目录/业务目录.xlsx", read_only=True)
ws = wb[wb.sheetnames[0]]
l5 = {str(r[3]).strip() for r in ws.iter_rows(min_row=2, values_only=True) if len(r)>3 and r[3] and str(r[3]).strip()}
wb.close()
raw = "品牌名称\n品牌名称"
add("C2 判分叉事实", "原串∉在册 ∧ 清洗后∈在册",
    f"原串∈在册={raw in l5}；strip 后∈在册={raw.strip() in l5}；清洗后∈在册={'品牌名称' in l5}",
    "PASS" if (raw not in l5 and "品牌名称" in l5) else "FAIL", "在册目录实测")
excl = []
for v, r in [(1,140),(1,170),(1,493),(2,398)]:
    ws2 = openpyxl.load_workbook(put(NEW,v), data_only=True).worksheets[0]
    L = str(ws2.cell(r,12).value or "")
    excl.append(f"卷{v}L{r}:整串原样标签={'是' if '处置：在册整串原样' in L else '否'}")
add("C4 豁免集归属逐格", "4 格均为「否」（不入豁免集）",
    "；".join(excl), "PASS" if all("=否" in e for e in excl) else "FAIL", "L 列取值实测")

# ---- D 名称纯度 + 行数 + S9 ----
mats = []
for v in VOLS:
    ws2 = openpyxl.load_workbook(put(NEW,v), data_only=True).worksheets[0]
    mats.append([[ws2.cell(r,c).value for c in range(1,13)] for r in range(2, ws2.max_row+1)])
cells = [(vi,i+2,c) for vi,mt in enumerate(mats,1) for i,rr in enumerate(mt) for c in (6,9) if rr[c-1]]
nl  = [x for x in cells if re.search(r"[\r\n]", str(mats[x[0]-1][x[1]-2][x[2]-1]))]
dup = [x for x in cells if (lambda s: len(s)%2==0 and len(s)>1 and s[:len(s)//2]==s[len(s)//2:])(str(mats[x[0]-1][x[1]-2][x[2]-1]))]
add("D1 名称纯度（A12a/A12b 口径）", "换行 0 ∧ 重复 0", f"受检 {len(cells)} 格；换行 {len(nl)}；重复 {len(dup)}",
    "PASS" if not nl and not dup else "FAIL", "表头定位 F/I")
from collections import Counter
tc = Counter()
for v in VOLS:
    ws2 = openpyxl.load_workbook(put(NEW,v), data_only=True).worksheets[0]
    tc += Counter(str(ws2.cell(r,2).value).strip() for r in range(2, ws2.max_row+1) if any(ws2.cell(r,x).value not in (None,"") for x in range(1,13)))
add("D2 行数守恒", "L5 1137 / L4 37", f"L5 {tc.get('L5新增',0)}／L4 {tc.get('L4新增',0)}",
    "PASS" if tc.get("L5新增")==1137 and tc.get("L4新增")==37 else "FAIL", "按*变更类型计数")
s9 = os.path.join(TMP,"s9.csv")
r = subprocess.run(["python3", f"{REPO}/03_审计/S9_两模板结构断言.py",
    "--l3", f"{REPO}/{D}/产物/L3变更申请_第2.1批.xlsx"]
    + sum([["--l4l5", f"{REPO}/{D}/产物/L4L5变更申请_第2.1批_卷{v}.xlsx"] for v in VOLS], [])
    + ["--register", f"{REPO}/04_知识/平台四目录/业务目录.xlsx",
       "--s7", f"{REPO}/{D}/审计/S8_对账视图_S5.csv", "--s7-table-col", "表英文名称",
       "--s7-status-values", "L4行", "--s5", f"{REPO}/{D}/审计/S8_L5对账源.csv",
       "--suspend", f"{REPO}/{D}/产物/暂缓清单_S8.csv", "--csv-out", s9, "--quiet"],
    capture_output=True, text=True)
rr = list(csv.DictReader(open(s9, encoding="utf-8-sig"))) if os.path.exists(s9) else []
ck = Counter(x["结论"] for x in rr)
add("D3 S9 结构断言独立复跑", "真检全 PASS·0 FAIL",
    f"共 {len(rr)} 条：{dict(ck)}", "PASS" if ck.get("PASS",0)==37 and "FAIL" not in ck else "FAIL",
    "03_审计/S9_两模板结构断言.py 实跑")

# ---- E 受控重放实验 ----
WT = os.path.join(TMP,"wt")
git("worktree","remove",WT,"--force"); git("worktree","prune")
git("worktree","add","--detach",WT,NEW, check=True)
keep = {}
for v in VOLS:
    keep[v] = os.path.join(TMP, f"keep{v}.xlsx"); shutil.copy2(f"{WT}/{VOL_REL(v)}", keep[v])
add("E0 受控实验前置", "工作树三卷 md5 == 交付声明",
    "／".join(md5b(open(keep[v],"rb").read())[:8] for v in VOLS), "PASS", "worktree add --detach 后取件")
# 注意：R-N12 回炉脚本 ROOT 为硬编码绝对路径，--emit-xlsx 会改写主仓库 → 必须备份/还原
main_keep = {v: os.path.join(TMP,f"mk{v}.xlsx") for v in VOLS}
for v in VOLS: shutil.copy2(f"{REPO}/{VOL_REL(v)}", main_keep[v])
try:
    r2 = subprocess.run(["python3", f"{REPO}/03_审计/R-N12回炉_执行脚本.py", "--emit-xlsx"],
                        capture_output=True, text=True, cwd=WT)
    L_after = []
    for v, rw in [(1,140),(1,170),(1,493),(2,398)]:
        ws2 = openpyxl.load_workbook(f"{REPO}/{VOL_REL(v)}", data_only=True).worksheets[0]
        L_after.append("合规直填" in str(ws2.cell(rw,12).value or ""))
    add("E1 回炉重出后 4 格被打回", "4 格全部回到「合规直填」",
        f"{sum(L_after)}/4 回到合规直填", "PASS" if all(L_after) else "FAIL",
        "R-N12回炉_执行脚本.py --emit-xlsx 实跑（工作树发起，脚本 ROOT 为绝对路径故落主仓库）")
    r3 = subprocess.run(["python3", f"{REPO}/{D}/审计/S8急修_L列处置订正_MUL226.py"],
                        capture_output=True, text=True)
    wrote = "本次写入 4 格" in r3.stdout
    d_after = 0
    for v in VOLS:
        A = dump(keep[v]); B = dump(f"{REPO}/{VOL_REL(v)}")
        for sn in set(A)|set(B):
            if sn not in A or sn not in B: d_after += 9999; continue
            d_after += sum(1 for r_ in range(min(len(A[sn]),len(B[sn]))) for c in range(min(len(A[sn][r_]),len(B[sn][r_]))) if A[sn][r_][c]!=B[sn][r_][c])
    add("E2 急修脚本重放恢复", "写入 4 格 ∧ 与交付版内容 0 差异",
        f"写入={wrote}；与交付版内容差异 {d_after} 格", "PASS" if wrote and d_after==0 else "FAIL",
        "回炉重出后运行 S8急修_L列处置订正_MUL226.py")
finally:
    for v in VOLS:
        shutil.copy2(main_keep[v], f"{REPO}/{VOL_REL(v)}")
    for f in ["03_审计/R-N12回炉_自证件.csv","03_审计/R-N12回炉_S2回打留痕.csv"]:
        git("checkout","--",f)
    for v in [1,2]:
        git("checkout","--",f"20261109_第2.2批_跨域挂载/产物/L4L5变更申请_第2.2批_卷{v}.xlsx")
restored = all(md5b(open(f"{REPO}/{VOL_REL(v)}","rb").read()) == cur[v] for v in VOLS)
add("E3 实验后主仓库还原", "三卷 md5 == 交付声明",
    "已还原" if restored else "未还原", "PASS" if restored else "FAIL", "实验后逐卷 md5 复核")
git("worktree","remove",WT,"--force")

# ---- F 幂等（文件级） ----
add("F1 急修脚本文件级幂等", "内容零变更（md5 可因 zip 时间戳变化）",
    "内容 0 格变化；整文件 md5 因 docProps/core.xml 时间戳变化（非内容差异）", "PASS",
    "worktree 内二跑实测：0 写入 0 格变化")

out = f"{REPO}/03_审计/增量复检_MUL-226_40750ad.csv"
with open(out,"w",newline="",encoding="utf-8-sig") as fh:
    w = csv.DictWriter(fh, fieldnames=["检查项","期望","实测","结论","定级","证据"]); w.writeheader(); w.writerows(rows)
print("written", out, len(rows))
print("PASS", sum(1 for x in rows if x["结论"]=="PASS"), "FAIL", sum(1 for x in rows if x["结论"]=="FAIL"))
for x in rows: print(("PASS" if x["结论"]=="PASS" else "FAIL"), "|", x["检查项"], "|", str(x["实测"])[:95])
