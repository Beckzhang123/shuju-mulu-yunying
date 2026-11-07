# -*- coding: utf-8 -*-
"""E2E-V2 R3-S9 · 官方规则终检变异测试（派发单⑥.6 五类必含，各自须命中预期断言）
重跑：python3 "20261108_E2E_V2三轮/审计/R3/R3_S9_突变测试.py"
"""
import csv, os, shutil, subprocess, sys, hashlib
import openpyxl

REPO = "/home/knodo/catalog-workspace"; TDIR = "20261108_E2E_V2三轮"
OUT = f"{REPO}/{TDIR}/产物/R3"; AUD = f"{REPO}/{TDIR}/审计/R3"
MUT = f"{AUD}/_mut"; CHK = f"{AUD}/R3_S9_官方规则终检.py"
P = ["R3_S8_①数据资产盘点_输入_填充_财务管理.xlsx", "R3_S8_②L3变更申请_财务管理.xlsx",
     "R3_S8_③L4L5变更申请_财务管理.xlsx", "R3_S8_④业务表挂载目录输入_财务管理.xlsx",
     "R3_S8_⑤逻辑实体导入_L4新增_财务管理.xlsx", "R3_S8_暂缓清单_财务管理.csv",
     "R3_S8_填写说明_财务管理.md"]


def W(d, i): return openpyxl.load_workbook(f"{d}/{P[i]}")
def S(w, d, i): w.save(f"{d}/{P[i]}")


def m1(d):
    w = W(d, 0); w["物理表-字段明细"].cell(2, 5).value = "未知"; S(w, d, 0)


def m2(d):   # ③ 空表塞一行在册同名 L4（汇率设置 ∈ 014∪混合）
    w = W(d, 2); ws = w["变更申请明细"]
    for c, v in [(1, 1), (2, "L4新增"), (3, "财务管理"), (4, "财务主数据"), (5, "财务结算基础信息"),
                 (6, "汇率设置"), (8, "STA_EXCHANGE_RATE"), (12, "变异注入：在册同名 L4")]:
        ws.cell(2, c, v)
    S(w, d, 2)


def m3(d):
    w = W(d, 3); w["表基本信息"].cell(2, 11).value = None; S(w, d, 3)


def m4(d):
    w = W(d, 1); w["L3变更申请明细"].cell(1, 1).value = "*变更类型X"; S(w, d, 1)


def m5(d):
    w = W(d, 3); ws = w["表基本信息"]
    for r in range(2, ws.max_row + 1):
        v = ws.cell(r, 12).value or ""
        if "待人工审批后方可批量执行" in v:
            ws.cell(r, 12).value = v + "（已于本批执行挂载）"; break
    S(w, d, 3)


CASES = [("M1-①字段类型填未知", m1, "R5-5"),
         ("M2-③塞在册同名L4", m2, "R2-6"),
         ("M3-④对接人清空", m3, "R3-4"),
         ("M4-②表头改一字", m4, "G1-1"),
         ("M5-④高置信加间隔式可执行措辞", m5, "R7-1")]

if os.path.isdir(MUT): shutil.rmtree(MUT)
os.makedirs(MUT)
rows = []; allred = True
for name, fn, must in CASES:
    c = name.split("-")[0]; d = f"{MUT}/{c}"; os.makedirs(d)
    for x in P: shutil.copy(f"{OUT}/{x}", f"{d}/{x}")
    shutil.copy(f"{AUD}/R3_S8_折叠取值口径留痕_财务管理.csv", f"{d}/R3_S8_折叠取值口径留痕_财务管理.csv")
    fn(d)
    with open(f"{d}/R3_S8_md5清单_财务管理.txt", "w", encoding="utf-8") as fh:
        fh.write("# mutation copy\n")
        for x in P:
            fh.write(f"{hashlib.md5(open(f'{d}/{x}','rb').read()).hexdigest()}  {x}\n")
    env = dict(os.environ, R9_OUT=d, R9_AUD=d)
    r = subprocess.run([sys.executable, CHK], capture_output=True, text=True, env=env)
    fails = [l for l in r.stdout.splitlines() if l.startswith("FAIL ")]
    hit = [l for l in fails if l.startswith(f"FAIL {must} ") or f"FAIL {must} " in l]
    red = r.returncode != 0 and len(hit) > 0
    allred &= red
    rows.append([name, must, "返红（命中预期断言）" if red else "未返红/未命中预期断言",
                 str(len(fails)), (hit[0] if hit else (fails[0] if fails else ""))[:140]])
    print(("RED  " if red else "MISS ") + name + f" → 预期 {must} | FAIL {len(fails)} | " + rows[-1][4][:88])
shutil.rmtree(MUT)
with open(f"{AUD}/R3_S9_突变测试_官方规则终检.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["变异编号", "预期命中断言", "终检判定", "FAIL 断言数", "首个命中 FAIL"])
    for x in rows: w.writerow(x)
print(f"\n变异：{sum(1 for x in rows if x[2].startswith('返红'))}/{len(rows)} 返红且命中预期断言")
if not allred: raise SystemExit("[变异未全返红/未命中预期]")
print("MUTATION OK")
