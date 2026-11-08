# -*- coding: utf-8 -*-
"""MUL-113 S9 · 终检闸门「注入必红」突变测试
依据：过程纪律登记（6e69d71）第 2 条——任何闸门/断言须构造已知违例确认其返红；未做注入验证的闸门视为未验证。
做法：把 5 件交付复制到 审计/_突变测试/，逐项注入 1 处已知违例，跑 S9_全量终检.py（S9_MUT_DIR 模式），
      要求目标断言 FAIL；每次注入前从原件重置。产物：审计/S9_突变测试_官方规则终检.csv
重跑：python3 "20261108_生产制造域验证/审计/S9_突变测试.py"
"""
import csv, os, re, json, shutil, subprocess, sys
import openpyxl

REPO = "/home/knodo/catalog-workspace"
TDIR = "20261108_生产制造域验证"
OUT = f"{REPO}/{TDIR}/产物"
AUD = f"{REPO}/{TDIR}/审计"
MUT = f"{AUD}/_突变测试"
FILES = ["S8_①数据资产盘点_输入_生产制造.xlsx", "S8_②L3变更申请_生产制造.xlsx",
         "S8_③L4L5变更申请_生产制造.xlsx", "S8_④业务表挂载目录输入_生产制造.xlsx",
         "S8_⑤逻辑实体导入_L4新增_生产制造.xlsx", "S8_暂缓清单_生产制造.csv",
         "S8_填写说明_生产制造.md"]


def reset():
    if os.path.isdir(MUT):
        shutil.rmtree(MUT)
    os.makedirs(MUT)
    for f in FILES:
        shutil.copy2(f"{OUT}/{f}", f"{MUT}/{f}")


def edit_cell(fn, sheet, row, col, val):
    p = f"{MUT}/{fn}"
    wb = openpyxl.load_workbook(p)
    wb[sheet].cell(row, col).value = val
    wb.save(p)


def _append_cell(fn, sheet, row, col, suffix):
    p = f"{MUT}/{fn}"
    wb = openpyxl.load_workbook(p)
    ws = wb[sheet]
    ws.cell(row, col).value = str(ws.cell(row, col).value or "") + suffix
    wb.save(p)


def run_s9():
    env = dict(os.environ, S9_MUT_DIR=MUT)
    r = subprocess.run([sys.executable, f"{AUD}/S9_全量终检.py"], capture_output=True, text=True, env=env)
    m = re.search(r"\{.*\}", r.stdout, re.S)
    if not m:
        return {"fails": [{"no": "SCRIPT_ERROR", "item": r.stderr[-300:]}]}
    return json.loads(m.group(0))


CASES = [
    ("M1", "① 字段类型注入『未知』（禁填值回潮）", "A-04",
     lambda: edit_cell(FILES[0], "物理表-字段明细", 2, 5, "未知")),
    ("M2", "① 样例数据注入虚构值", "A-08",
     lambda: edit_cell(FILES[0], "物理表-字段明细", 2, 8, "RF20250601001")),
    ("M3", "③ 物理表名注入『表@库』复合键", "C-13",
     lambda: edit_cell(FILES[2], "变更申请明细", 2, 8, "bl_wms_welfare_shoe_in@db_uc_scm")),
    ("M4", "④ 表类型注入越界值『关系型』", "D-04",
     lambda: edit_cell(FILES[3], "表基本信息", 2, 6, "关系型")),
    ("M5", "⑤ 目录路径注入『只建L4（挂靠 x）』处置文本", "E-08",
     lambda: edit_cell(FILES[4], "逻辑实体", 3, 1, "只建L4（挂靠 生产库存）")),
    ("M6", "暂缓清单删除 1 行（完备性）", "F-06",
     lambda: _del_defer_row()),
    ("M7", "③ 备注注入历史对照「10/13」", "R0-8",
     lambda: _append_cell(FILES[2], "变更申请明细", 2, 12, "；历史对照 10/13")),
    ("M8", "① 字段注释注入 U+FFFD", "R0-9",
     lambda: _append_cell(FILES[0], "物理表-字段明细", 2, 6, "\ufffd")),
]


def _del_defer_row():
    p = f"{MUT}/{FILES[5]}"
    rows = list(csv.reader(open(p, encoding="utf-8-sig")))
    with open(p, "w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows([rows[0]] + rows[2:])


res = []
for cid, desc, target, apply in CASES:
    reset()
    apply()
    out = run_s9()
    got = {x["no"] for x in out.get("fails", [])}
    # 目标断言返红即通过（允许连带其它断言同时返红）
    ok = target in got
    res.append([cid, desc, target, "FAIL(红)" if ok else "PASS(仍绿=闸门失效)",
                "；".join(sorted(got))[:400], "PASS" if ok else "FAIL"])
    print(cid, target, "->", "RED" if ok else "STILL GREEN", sorted(got)[:12])

reset()
shutil.rmtree(MUT)

with open(f"{AUD}/S9_突变测试_官方规则终检.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["序号", "突变项", "目标断言", "注入后结果", "同时返红断言", "结论"])
    for i, r in enumerate(res, 1):
        w.writerow([i] + r)
print(json.dumps({"cases": len(res), "pass": sum(1 for r in res if r[5] == "PASS")}, ensure_ascii=False))
