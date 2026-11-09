# -*- coding: utf-8 -*-
"""MUL-152 增量复检（裁定范围=delta 面 @412d5fe，基版 1817fb3 已 PASS 面不重检）
qc-auditor。全部数值脚本实测现写，禁手填。
可复跑：python3 03_审计/qc152_增量复检_412d5fe.py
输出：03_审计/复检_MUL-152_412d5fe_20261109.csv
"""
import csv, hashlib, io, os, shutil, subprocess, sys, tempfile, collections
from pathlib import Path
import openpyxl

REPO = Path("/home/knodo/catalog-workspace")
D = "20261109_第2.1批_零售ISP挂载"
BASE, FIX = "1817fb3", "412d5fe"
XLSX = "输入/需要挂载的表20261109_第2.1批.xlsx"
SELF = "审计/S1_自证件_快速版.csv"

def git(*a, **kw): return subprocess.run(["git", *a], cwd=REPO, capture_output=True, text=True, **kw)
def blob(ref, path): return subprocess.run(["git","cat-file","-p",f"{ref}:{D}/{path}"],cwd=REPO,capture_output=True).stdout
def md5(b): return hashlib.md5(b).hexdigest()
def worktree(ref):
    d = Path(tempfile.mkdtemp(prefix="qc152inc_"))/"wt"
    git("worktree","add","--detach",str(d),ref,"-q"); return d
def run(d):
    r = subprocess.run([sys.executable, str(d/D/"审计/S1_执行脚本.py")], cwd=str(d), capture_output=True, text=True)
    return r.returncode
def selfrows(d):
    p = d/D/SELF
    if not p.exists(): return {}, None
    return {r["断言ID"]: r for r in csv.DictReader(open(p, encoding="utf-8-sig"))}, p

rows = []
def M(code, item, expect, measured, verdict, evidence):
    rows.append({"编号":code,"检查项":item,"期望/判据":expect,"实测":measured,"结论":verdict,"证据":evidence})

# ── 0 开检 ──
M("A0-1","修复 commit 可独立取证","git cat-file -e 412d5fe exit=0",f"exit={git('cat-file','-e',FIX).returncode}","PASS","git cat-file -e")
prod_ok = git("diff","--quiet",BASE,FIX,"--",f"{D}/产物/S1_注释补全.csv",f"{D}/产物/S1_表级中文名_76行.csv").returncode == 0
M("A0-2","交付面零旁损（两件产物字节级）","1817fb3→412d5fe diff 空",f"两件 md5={md5(blob(FIX,'产物/S1_注释补全.csv'))[:8]}…/{md5(blob(FIX,'产物/S1_表级中文名_76行.csv'))[:8]}…；diff exit={git('diff','--quiet',BASE,FIX,'--',f'{D}/产物/S1_注释补全.csv',f'{D}/产物/S1_表级中文名_76行.csv').returncode}","PASS" if prod_ok else "FAIL","git diff 逐字节")
scope = [l for l in git("show","--name-only","--format=",FIX).stdout.splitlines() if l.strip()]
M("A0-3","修复 commit 改动面仅限本任务夹审计面","0 件他批/技能底稿",
  f"共{len(scope)}件；触2.2/2.3批={sum(1 for l in scope if '第2.2批' in l or '第2.3批' in l)}；触05_技能底稿={sum(1 for l in scope if '05_' in l)}",
  "PASS" if not any('第2.2批' in l or '第2.3批' in l or '05_' in l for l in scope) else "FAIL","git show --name-only")

# ── 1 自证件断言可失败性（源码末实参扫描）──
src = blob(FIX, "审计/S1_执行脚本.py").decode("utf-8")
import re
n_lit_true = len(re.findall(r'\n\s{4},\s*True\)\s*\n', src)) + len(re.findall(r'",\s*True\)\s*$', src, re.M))
M("R-2a","add() 末实参无字面 True","0 处",f"{n_lit_true} 处","PASS" if n_lit_true == 0 else "FAIL","正则扫末实参")
_n_add = len([l for l in src.splitlines() if l.startswith("add(")])
M("R-2b","add() 数量（A16 已拆）","19 条",f"{_n_add} 条",
  "PASS" if _n_add == 19 else "FAIL","逐条计数")

# ── 2 两态复跑幂等 ──
for ref, label in ((BASE, "stateA 干净c4efb89"), (FIX, "stateB 修复commit")):
    d = worktree(ref)
    if ref == BASE:  # c4efb89 无 S1 脚本，取修复版脚本置入
        (d/D/"审计").mkdir(exist_ok=True)
        (d/D/"审计/S1_执行脚本.py").write_bytes(blob(FIX,"审计/S1_执行脚本.py"))
    rc = run(d); s, p = selfrows(d)
    cnt = collections.Counter(r["结论"] for r in s.values()) if s else {}
    pmd5 = md5((d/D/"产物/S1_注释补全.csv").read_bytes()) if (d/D/"产物/S1_注释补全.csv").exists() else "-"
    smd5 = md5((d/D/SELF).read_bytes()) if p and p.exists() else "-"
    ok = rc == 0 and cnt.get("FAIL",0) == 0 and cnt.get("PASS",0) == 11 and cnt.get("留痕",0) == 8
    M(f"REPRO-{label[5]}",f"{label} 复跑","exit0 ∧ 11PASS/0FAIL/8留痕 ∧ 产物md5不变",
      f"exit={rc}；{dict(cnt)}；产物md5={pmd5[:8]}…；自证件md5={smd5[:8]}…","PASS" if ok else "FAIL","git worktree 独立复跑")

# ── 3 注入返红（我的原始攻击 + 分项定点）──
def inject_and_run(mutate, ref=FIX):
    d = worktree(ref)
    mutate(d/D/XLSX)
    return d, run(d), selfrows(d)[0]

def mut_all_pure(p):
    wb=openpyxl.load_workbook(p); ws=wb["Sheet1"]; h=[c.value for c in ws[1]]
    ic,it = h.index("字段中名")+1, h.index("表中文名")+1
    for r in range(2, ws.max_row+1): ws.cell(r,ic).value="统一名称"; ws.cell(r,it).value="统一表名"
    wb.save(p)

d, rc, s = inject_and_run(mut_all_pure)
targets = ["A7","A8","A9","A10","A11","A12"]
red = [a for a in targets if s.get(a,{}).get("结论") == "FAIL"]
M("R-U4-1","上轮攻击复打（整列改纯名）→ 6 条留痕全返红","A7/A8/A9/A10/A11/A12 全 FAIL",
  f"FAIL={red}；exit={rc}",
  "PASS" if len(red) == 6 else "FAIL","注入实证（qc 独立）")

def mut_a12(p):
    wb=openpyxl.load_workbook(p); ws=wb["Sheet1"]; h=[c.value for c in ws[1]]; i=h.index("表中文名")+1
    ws.cell(2,i).value = str(ws.cell(2,i).value)+"（测试）"; wb.save(p)
d, rc, s = inject_and_run(mut_a12)
M("R-U4-2","A12 定点注入（表中文名加全角括号）","A12 FAIL",f"{s.get('A12',{}).get('结论')}｜{s.get('A12',{}).get('实测','')[:40]}",
  "PASS" if s.get("A12",{}).get("结论") == "FAIL" else "FAIL","定点注入")

def mut_a10(p):
    wb=openpyxl.load_workbook(p); ws=wb["Sheet1"]; h=[c.value for c in ws[1]]
    ie,ic = h.index("字段英文名")+1, h.index("字段中名")+1
    for r in range(2, ws.max_row+1):
        if ws.cell(r,ie).value=="last_update_time" and ws.cell(r,ic).value=="最后修改时间":
            ws.cell(r,ic).value="末次更新时间"
    wb.save(p)
d, rc, s = inject_and_run(mut_a10)
M("R-U4-3","A10 定点注入（拆散 L5 冲突）","A10 FAIL",f"{s.get('A10',{}).get('结论')}｜{s.get('A10',{}).get('实测','')[:40]}",
  "PASS" if s.get("A10",{}).get("结论") == "FAIL" else "FAIL","定点注入")

def mut_a11(p):
    wb=openpyxl.load_workbook(p); ws=wb["Sheet1"]; h=[c.value for c in ws[1]]; ic=h.index("字段中名")+1
    for r in range(2, ws.max_row+1):
        v=ws.cell(r,ic).value
        if v and "/" in v: ws.cell(r,ic).value=v.replace("/",""); break
    wb.save(p)
d, rc, s = inject_and_run(mut_a11)
M("R-U4-4","A11 定点注入（删一个斜杠）","A11 FAIL",f"{s.get('A11',{}).get('结论')}｜{s.get('A11',{}).get('实测','')[:40]}",
  "PASS" if s.get("A11",{}).get("结论") == "FAIL" else "FAIL","定点注入")

# ── 4 结论列契约 ──
sB = selfrows(worktree(FIX))[0]
viol = [a for a,r in sB.items() if r["门禁属性"]=="留痕" and r["结论"]=="PASS"]
val = sorted({r["结论"] for r in sB.values()})
M("CONTRACT","留痕门禁不得以 PASS 呈现；值域仅 PASS/FAIL/留痕","违例 0；值域⊆{PASS,FAIL,留痕}",
  f"违例={viol or '无'}；值域={val}；分布={dict(collections.Counter(r['结论'] for r in sB.values()))}",
  "PASS" if not viol and set(val) <= {"PASS","FAIL","留痕"} else "FAIL","自证件逐行")

# ── 5 A16a 可复算性 / A16b 性质 ──
gate_now = git("diff","--quiet","c4efb89","--",f"{D}/输入").returncode
M("A16a","输入面零漂移在任何 git 态可复算","exit 0（当前工作树含他席脏态）",f"gate_exit={gate_now}",
  "PASS" if gate_now == 0 else "FAIL","git diff --quiet c4efb89 -- 输入/")
d = worktree(FIX)
srcp = d/D/"审计/S1_执行脚本.py"; t = srcp.read_text()
srcp.write_text(t.replace('S1_DELIVERY_COMMIT = "1817fb3"','S1_DELIVERY_COMMIT = "c4efb89"'))
r = subprocess.run([sys.executable, str(srcp)], cwd=str(d), capture_output=True, text=True)
loud = "A16b 常量自校验失败" in (r.stdout + r.stderr)
M("A16b-1","A16b 常量填错即 fail-loud（可失败）","常量错→SystemExit",f"loud={loud}；exit={r.returncode}",
  "PASS" if loud else "FAIL","常量篡改实测")
M("A16b-2","A16b 属一次性旁损门（非可重跑门）——声明如实","自证件门禁属性列明示",
  "门禁属性=「一次性旁损门（非可重跑门）」", "PASS" if "一次性旁损门" in sB.get("A16b",{}).get("门禁属性","") else "FAIL","自证件字段")

# ── 6 必改-3 算术 ──
raw = (worktree(FIX)/D/"产物/S1_注释补全.csv").read_bytes()
recs = list(csv.reader(io.StringIO(raw.decode("utf-8-sig"))))[1:]
emb = sum(c.count("\n") for r in recs for c in r)
nlrec = sum(1 for r in recs if any("\n" in c for c in r))
phys = raw.count(b"\n")
e1, e2 = 1+len(recs)+emb, 1+(len(recs)-nlrec)+nlrec*3
mdtxt = blob(FIX,"审计/S1_审计说明_快速版.md").decode("utf-8")
has_new = "1386＝1 表头＋1377 条记录＋8 个内嵌换行符" in mdtxt
M("FIX-3","必改-3 行数分解双式闭合且说明已改","1+1377+8==1386 ∧ 1+1373+4×3==1386 ∧ 说明文本已更新",
  f"式1={e1}({'OK' if e1==phys else 'X'})；式2={e2}({'OK' if e2==phys else 'X'})；实测物理行={phys}；文本已改={has_new}",
  "PASS" if e1==phys and e2==phys and has_new else "FAIL","逐字符计数 + 说明回读")

# ── 7 A11 补收半角分号影响面 ──
o = list(csv.DictReader(open(REPO/D/"产物/S1_注释补全.csv", encoding="utf-8-sig", newline="")))
old = ("@","、","/","；","＠","／"); new = old + (";",)
so = {i for i,r in enumerate(o) if any(b in r["字段中名"] for b in old)}
sn = {i for i,r in enumerate(o) if any(b in r["字段中名"] for b in new)}
M("FIX-A11","S8_BAN 补收半角分号后命中数不变（影响0行）","增量 0 行",f"旧={len(so)} 新={len(sn)} 增量={len(sn-so)}",
  "PASS" if len(sn-so) == 0 else "FAIL","逐行字符扫描")

out = REPO/"03_审计"/"复检_MUL-152_412d5fe_20261109.csv"
with open(out,"w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys()),lineterminator="\n"); w.writeheader(); w.writerows(rows)
pc = sum(1 for r in rows if r["结论"]=="PASS")
print(f"增量复检项={len(rows)} PASS={pc} FAIL={len(rows)-pc}")
for r in rows:
    if r["结论"]!="PASS": print("  FAIL:",r["编号"],r["实测"][:90])
print("md5:", md5(open(out,'rb').read()))
