# -*- coding: utf-8 -*-
"""E2E-V2 R1-S9 · 官方规则终检突变测试（证明断言非空转）
机制：产物整份拷到 审计/R1/_mut/<case>/，注入 1 处官方规则违规，以 S9_OUT 指向副本重跑
      R1_S9_官方规则终检.py，要求退出码≠0。跑完删 _mut/。
重跑：python3 "20261108_E2E_V2三轮/审计/R1/R1_S9_突变测试.py"
"""
import csv, os, shutil, subprocess, sys, hashlib
import openpyxl

REPO="/home/knodo/catalog-workspace"; TDIR="20261108_E2E_V2三轮"
OUT=f"{REPO}/{TDIR}/产物/R1"; AUD=f"{REPO}/{TDIR}/审计/R1"
MUT=f"{AUD}/_mut"; CHK=f"{AUD}/R1_S9_官方规则终检.py"
P=["R1_S8_①数据资产盘点_输入_填充_财务管理.xlsx","R1_S8_②L3变更申请_财务管理.xlsx",
   "R1_S8_③L4L5变更申请_财务管理.xlsx","R1_S8_④业务表挂载目录输入_财务管理.xlsx",
   "R1_S8_⑤逻辑实体导入_L4新增_财务管理.xlsx","R1_S8_暂缓清单_财务管理.csv",
   "R1_S8_填写说明_财务管理.md"]
def W(d,i): return openpyxl.load_workbook(f"{d}/{P[i]}")
def S(wb,d,i): wb.save(f"{d}/{P[i]}")
def m1(d):
    w=W(d,1); w["L3变更申请明细"].cell(1,1).value="*变更类型X"; S(w,d,1)
def m2(d):
    w=W(d,2); w["变更申请明细"].cell(2,7).value="某存量L4"; S(w,d,2)
def m3(d):
    w=W(d,3); w["表基本信息"].cell(2,11).value=None; S(w,d,3)
def m4(d):
    w=W(d,0); w["物理表-字段明细"].cell(2,5).value="未知"; S(w,d,0)
def m5(d):
    w=W(d,3); w["表基本信息"].cell(2,6).value="业务表"; S(w,d,3)
CASES=[("M1-②L3表头改名",m1),("M2-③L4新增行填被合并L4",m2),("M3-④对接人清空",m3),
       ("M4-①字段类型填未知",m4),("M5-④表类型越界",m5)]
if os.path.isdir(MUT): shutil.rmtree(MUT)
os.makedirs(MUT); rows=[]; allred=True
for name,fn in CASES:
    c=name.split("-")[0]; d=f"{MUT}/{c}"; os.makedirs(d)
    for x in P: shutil.copy(f"{OUT}/{x}", f"{d}/{x}")
    shutil.copy(f"{AUD}/R1_S8_折叠取值口径留痕_财务管理.csv", f"{d}/R1_S8_折叠取值口径留痕_财务管理.csv")
    fn(d)
    # 副本自证清单按副本重算：确保由「官方规则断言」而非 md5 比对兜底判红
    with open(f"{d}/R1_S8_md5清单_财务管理.txt","w",encoding="utf-8") as fh:
        fh.write("# mutation copy\n")
        for x in P[:7]:
            fh.write(f"{hashlib.md5(open(f'{d}/{x}','rb').read()).hexdigest()}  {x}\n")
    env=dict(os.environ,S9_OUT=d,S9_AUD=d)
    r=subprocess.run([sys.executable,CHK],capture_output=True,text=True,env=env)
    if r.returncode!=0 and not [l for l in r.stdout.splitlines() if l.startswith("FAIL ")]:
        print("   [stderr]", (r.stderr or "").strip().splitlines()[-1:] )
    fails=[l for l in r.stdout.splitlines() if l.startswith("FAIL ")]
    red=r.returncode!=0 and len(fails)>0
    allred&=red
    rows.append([name,"返红（终检 FAIL）" if red else "未返红（违规逃逸！）",str(len(fails)),fails[0][:120] if fails else ""])
    print(("RED  " if red else "MISS ")+name+f" | FAIL {len(fails)} | "+(fails[0][:90] if fails else ""))
shutil.rmtree(MUT)
with open(f"{AUD}/R1_S9_突变测试_官方规则终检.csv","w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f,lineterminator="\n"); w.writerow(["突变编号","终检判定","FAIL 断言数","首个 FAIL 断言"])
    for x in rows: w.writerow(x)
print(f"\n突变：{sum(1 for x in rows if x[1].startswith('返红'))}/{len(rows)} 返红")
if not allred: raise SystemExit("[突变未全返红]")
print("MUTATION OK")
