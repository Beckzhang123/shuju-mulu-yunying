# -*- coding: utf-8 -*-
"""E2E-V2 R1-S8 · 全量终检突变测试（证明终检断言非空转：注入缺陷必须返红）

机制：把正式产物整份拷到 审计/R1/_mut/<case>/，对副本注入 1 处缺陷，
      以 S8_OUT 指向副本重跑 R1_S8_断言_全量终检.py，要求退出码≠0（有 FAIL）。
      跑完删除 _mut/（不留在白名单内）。
重跑：python3 "20261108_E2E_V2三轮/审计/R1/R1_S8_突变测试.py"
"""
import csv, os, shutil, subprocess, sys
import openpyxl

REPO = "/home/knodo/catalog-workspace"
TDIR = "20261108_E2E_V2三轮"
OUT = f"{REPO}/{TDIR}/产物/R1"
AUD = f"{REPO}/{TDIR}/审计/R1"
MUTROOT = f"{AUD}/_mut"
CHK = f"{AUD}/R1_S8_断言_全量终检.py"
PRODS = ["R1_S8_①数据资产盘点_输入_填充_财务管理.xlsx", "R1_S8_②L3变更申请_财务管理.xlsx",
         "R1_S8_③L4L5变更申请_财务管理.xlsx", "R1_S8_④业务表挂载目录输入_财务管理.xlsx",
         "R1_S8_⑤逻辑实体导入_L4新增_财务管理.xlsx", "R1_S8_暂缓清单_财务管理.csv",
         "R1_S8_填写说明_财务管理.md"]


def _out(case, idx):
    d = f"{MUTROOT}/{case}" if os.path.isdir(f"{MUTROOT}/{case}") else case
    return f"{d}/{PRODS[idx]}"


def wb_of(case, name):
    return openpyxl.load_workbook(f"{MUTROOT}/{case}/{name}" if os.path.isdir(f"{MUTROOT}/{case}") else f"{case}/{name}")


def m1(case):   # ① 字段类型填 '未知'（值级五条② 违规）
    wb = wb_of(case, PRODS[0]); ws = wb["物理表-字段明细"]; ws.cell(2, 5, "未知"); wb.save(_out(case, 0))


def m2(case):   # ③ 物理表名写成 表@库 复合键（名称纯度违规）
    wb = wb_of(case, PRODS[2]); ws = wb["变更申请明细"]; ws.cell(2, 8, "BI_REPORT_AREA@RETAIL_FRA"); wb.save(_out(case, 2))


def m3(case):   # ④ 表类型越界（枚举全量断言违规）
    wb = wb_of(case, PRODS[3]); ws = wb["表基本信息"]; ws.cell(2, 6, "业务表"); wb.save(_out(case, 3))


def m4(case):   # ⑤ 目录路径夹带处置结论文本（路径纯净违规）
    wb = wb_of(case, PRODS[4]); ws = wb["逻辑实体"]; ws.cell(3, 1, "只建L4（挂靠 费用凭证）"); wb.save(_out(case, 4))


def m5(case):   # ⑤ 逻辑属性名称清空（必填零空违规）
    wb = wb_of(case, PRODS[4]); ws = wb["逻辑实体"]; ws.cell(3, 4).value = None; wb.save(_out(case, 4))


def m6(case):   # ① 表注释改英文表名本体（值级五条① 违规）
    wb = wb_of(case, PRODS[0]); ws = wb["物理表-字段明细"]; ws.cell(2, 3, "BI_REPORT_AREA"); wb.save(_out(case, 0))


def m7(case):   # ③ 删一行（行数对账/双向闭合违规）
    wb = wb_of(case, PRODS[2]); ws = wb["变更申请明细"]; ws.delete_rows(2, 1); wb.save(_out(case, 2))


CASES = [("M1-字段类型填未知", m1), ("M2-③表名复合键", m2), ("M3-④表类型越界", m3),
         ("M4-⑤路径夹带结论", m4), ("M5-⑤必填清空", m5), ("M6-①表注释英文冒充", m6),
         ("M7-③少一行", m7)]

if os.path.isdir(MUTROOT):
    shutil.rmtree(MUTROOT)
os.makedirs(MUTROOT)
rows = []
allred = True
_only = sys.argv[1:] if len(sys.argv) > 1 else None
for name, fn in CASES:
    if _only and name.split("-")[0] not in _only:
        continue
    case = name.split("-")[0]
    d = f"{MUTROOT}/{case}"
    os.makedirs(d)
    for p in PRODS:
        shutil.copy(f"{OUT}/{p}", f"{d}/{p}")
    fn(d)
    # 副本自证清单按副本重算：确保「同一处规则」而非 md5 清单兜底判定
    import hashlib
    with open(f"{d}/R1_S8_md5清单_财务管理.txt", "w", encoding="utf-8") as fh:
        fh.write("# mutation copy\n")
        for p in PRODS:
            fh.write(f"{hashlib.md5(open(f'{d}/{p}','rb').read()).hexdigest()}  {p}\n")
    env = dict(os.environ, S8_OUT=d, S8_AUD=d)
    r = subprocess.run([sys.executable, CHK], capture_output=True, text=True, env=env)
    fails = [ln for ln in r.stdout.splitlines() if ln.startswith("FAIL ")]
    red = r.returncode != 0 and len(fails) > 0
    allred &= red
    rows.append([name, "返红（终检 FAIL）" if red else "未返红（缺陷逃逸！）",
                 str(len(fails)), fails[0][:120] if fails else ""])
    print(("RED  " if red else "MISS ") + name + f" | FAIL 项 {len(fails)} | " + (fails[0][:90] if fails else ""))

shutil.rmtree(MUTROOT)
with open(f"{AUD}/R1_S8_突变测试_全量终检.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["突变编号", "终检判定", "FAIL 断言数", "首个 FAIL 断言"])
    for x in rows:
        w.writerow(x)
print(f"\n突变测试：{sum(1 for x in rows if x[1].startswith('返红'))}/{len(rows)} 返红")
if not allred:
    raise SystemExit("[突变测试未全返红]")
print("MUTATION OK")
