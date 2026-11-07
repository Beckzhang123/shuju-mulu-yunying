# -*- coding: utf-8 -*-
"""E2E-V2 R2-S9 · 官方规则终检变异测试（证明断言非恒真；派发单⑥.6 四类必含＋间隔式措辞守卫）
机制：产物整份拷到 审计/R2/_mut/<case>/，注入 1 处违规，以 R9_OUT/R9_AUD 指向副本重跑
      R2_S9_官方规则终检.py，要求退出码≠0 且命中预期断言。
重跑：python3 "20261108_E2E_V2三轮/审计/R2/R2_S9_突变测试.py"
"""
import csv, os, shutil, subprocess, sys, hashlib, re
import openpyxl

REPO = "/home/knodo/catalog-workspace"; TDIR = "20261108_E2E_V2三轮"
OUT = f"{REPO}/{TDIR}/产物/R2"; AUD = f"{REPO}/{TDIR}/审计/R2"
MUT = f"{AUD}/_mut"; CHK = f"{AUD}/R2_S9_官方规则终检.py"
P = ["R2_S8_①数据资产盘点_输入_填充_财务管理.xlsx", "R2_S8_②L3变更申请_财务管理.xlsx",
     "R2_S8_③L4L5变更申请_财务管理.xlsx", "R2_S8_④业务表挂载目录输入_财务管理.xlsx",
     "R2_S8_⑤逻辑实体导入_L4新增_财务管理.xlsx", "R2_S8_暂缓清单_财务管理.csv",
     "R2_S8_填写说明_财务管理.md"]


def W(d, i): return openpyxl.load_workbook(f"{d}/{P[i]}")
def S(w, d, i): w.save(f"{d}/{P[i]}")


def m1(d):   # ① 字段类型填「未知」（值级五条② 违禁值）
    w = W(d, 0); w["物理表-字段明细"].cell(2, 5).value = "未知"; S(w, d, 0)


def m2(d):   # ③ 塞一个在册同名 L4（同名预检应拦）
    w = W(d, 2); w["变更申请明细"].cell(2, 6).value = "销售订单明细"; S(w, d, 2)


def m3(d):   # ④ 对接人清空（必填缺失）
    w = W(d, 3); w["表基本信息"].cell(2, 11).value = None; S(w, d, 3)


def m4(d):   # ② 表头改一字（列名逐字比对应拦）
    w = W(d, 1); w["L3变更申请明细"].cell(1, 1).value = "*变更类型X"; S(w, d, 1)


def m5(d):   # ④ 高置信行追加间隔式可执行措辞「（已于本批执行挂载）」（负向守卫应拦）
    w = W(d, 3); ws = w["表基本信息"]
    for r in range(2, ws.max_row + 1):
        v = ws.cell(r, 12).value or ""
        if "待人工审批后方可批量执行" in v:
            ws.cell(r, 12).value = v + "（已于本批执行挂载）"
            break
    S(w, d, 3)


CASES = [("M1-①字段类型填未知", m1, "R5-5"),
         ("M2-③塞在册同名L4", m2, "R2-6"),
         ("M3-④对接人清空", m3, "R3-4"),
         ("M4-②表头改一字", m4, "G1-1"),
         ("M5-④高置信加'已于本批执行挂载'", m5, "R7-1")]

if os.path.isdir(MUT): shutil.rmtree(MUT)
os.makedirs(MUT)
rows = []; allred = True
for name, fn, must in CASES:
    c = name.split("-")[0]; d = f"{MUT}/{c}"; os.makedirs(d)
    for x in P: shutil.copy(f"{OUT}/{x}", f"{d}/{x}")
    shutil.copy(f"{AUD}/R2_S8_折叠取值口径留痕_财务管理.csv", f"{d}/R2_S8_折叠取值口径留痕_财务管理.csv")
    fn(d)
    with open(f"{d}/R2_S8_md5清单_财务管理.txt", "w", encoding="utf-8") as fh:
        fh.write("# mutation copy\n")
        for x in P:
            fh.write(f"{hashlib.md5(open(f'{d}/{x}','rb').read()).hexdigest()}  {x}\n")
    env = dict(os.environ, R9_OUT=d, R9_AUD=d)
    r = subprocess.run([sys.executable, CHK], capture_output=True, text=True, env=env)
    fails = [l for l in r.stdout.splitlines() if l.startswith("FAIL ")]
    hit = [l for l in fails if f"FAIL {must} " in l or l.startswith(f"FAIL {must} ")]
    red = r.returncode != 0 and len(hit) > 0
    allred &= red
    rows.append([name, must, "返红（命中预期断言）" if red else "未返红/未命中预期断言",
                 str(len(fails)), (hit[0] if hit else (fails[0] if fails else ""))[:140]])
    print(("RED  " if red else "MISS ") + name + f" → 预期 {must} | FAIL {len(fails)} | " + (rows[-1][4][:90]))
shutil.rmtree(MUT)
with open(f"{AUD}/R2_S9_突变测试_官方规则终检.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["变异编号", "预期命中断言", "终检判定", "FAIL 断言数", "首个命中 FAIL"])
    for x in rows: w.writerow(x)
print(f"\n变异：{sum(1 for x in rows if x[2].startswith('返红'))}/{len(rows)} 返红且命中预期断言")
if not allred: raise SystemExit("[变异未全返红/未命中预期]")
print("MUTATION OK")
